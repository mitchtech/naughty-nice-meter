# Copied from the print-part skill (github.com/mitchtech, MIT) so this repository builds on its own.
# /// script
# requires-python = ">=3.10,<3.13"
# dependencies = [
#   "build123d>=0.13",
#   "trimesh>=4.4",
#   "rtree>=1.2",
#   "shapely>=2.0",
#   "numpy>=1.26",
#   "matplotlib>=3.8",
# ]
# ///
"""Build a parametric part script into printable files for Bambu Lab printers.

A part script is a Python file with:
  PARAMS = {...}                 every dimension, in mm, with its default
  def build(p) -> Part | dict    the part (or {name: Part} for several printed pieces),
                                 modeled in print orientation: Z up, bottom on the bed
  def expect(p, parts) -> dict   optional; sizes the finished mesh must measure
  def coupon(p) -> Part | dict   optional; small test-fit piece for a critical fit

Outputs per run:
  stl/<name>.stl, step/<name>.step   one file per printed piece
  part.3mf                           generic 3MF, all pieces on one plate
  <printer>.3mf                      Bambu Studio project, arranged and preset
  <printer>.gcode.3mf                sliced plate (with --slice)
  preview.png                        iso, top, front, side, and two cross-sections per piece
  report.json, params.json, source.py
  coupon/                            the same set for the coupon, when the script defines one

Rebuilding from an output directory's source.py starts from the params.json beside it,
so --set only needs the values that change.
"""

from __future__ import annotations

import argparse
import ast
import difflib
import importlib.util
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import trimesh
from shapely.geometry import LineString, MultiPoint, Polygon
from shapely.ops import polygonize, unary_union

DEFAULT_MATERIAL = "Bambu PETG Basic"  # filament family used when --filament is not given
PETG_DENSITY = 1.27  # g/cm3
MIN_WALL_MM = 0.8  # two 0.4 mm perimeters
OVERHANG_COS = np.cos(np.radians(44))  # underside normal within 44 deg of straight down; 45-degree chamfers pass
OVERHANG_WARN_MM2 = 25.0
DEFAULT_TOL_MM = 0.05

# Bambu printers: CLI alias -> (Bambu Studio machine preset, bed X, bed Y, max Z) in mm.
PRINTERS = {
    "p2s": ("Bambu Lab P2S 0.4 nozzle", 256, 256, 256),
    "p1s": ("Bambu Lab P1S 0.4 nozzle", 256, 256, 256),
    "p1p": ("Bambu Lab P1P 0.4 nozzle", 256, 256, 256),
    "x1c": ("Bambu Lab X1 Carbon 0.4 nozzle", 256, 256, 256),
    "x1e": ("Bambu Lab X1E 0.4 nozzle", 256, 256, 256),
    "a1": ("Bambu Lab A1 0.4 nozzle", 256, 256, 256),
    "a1mini": ("Bambu Lab A1 mini 0.4 nozzle", 180, 180, 180),
    "h2d": ("Bambu Lab H2D 0.4 nozzle", 325, 320, 325),
    "h2s": ("Bambu Lab H2S 0.4 nozzle", 340, 320, 340),
}
BAMBU_STUDIO_CANDIDATES = [
    "/Applications/BambuStudio.app/Contents/MacOS/BambuStudio",
    r"C:\Program Files\Bambu Studio\bambu-studio.exe",
    "/usr/bin/bambu-studio",
]


# --------------------------------------------------------------------------- part script


def load_script(path: Path):
    spec = importlib.util.spec_from_file_location("part_script", path)
    module = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(path.parent))  # let scripts import helpers or open files beside them
    spec.loader.exec_module(module)
    if not isinstance(getattr(module, "PARAMS", None), dict) or not callable(getattr(module, "build", None)):
        raise SystemExit(f"{path}: a part script needs a PARAMS dict and a build(p) function")
    return module


def parse_value(text: str):
    if text.lower() in ("true", "false"):
        return text.lower() == "true"
    try:
        return ast.literal_eval(text)
    except (ValueError, SyntaxError):
        return text


def resolve_params(defaults: dict, overrides: list[str]) -> dict:
    params = dict(defaults)
    for item in overrides:
        key, sep, raw = item.partition("=")
        if not sep:
            raise SystemExit(f"--set expects key=value, got {item!r}")
        if key not in defaults:
            close = difflib.get_close_matches(key, defaults, n=3)
            raise SystemExit(f"unknown parameter {key!r}" + (f"; did you mean {', '.join(close)}?" if close else ""))
        value, default = parse_value(raw), defaults[key]
        if isinstance(default, float) and isinstance(value, int) and not isinstance(value, bool):
            value = float(value)
        if default is not None and type(value) is not type(default):
            raise SystemExit(f"{key}: expected {type(default).__name__}, got {raw!r}")
        params[key] = value
    return params


def saved_params(script: Path, defaults: dict) -> dict:
    """Start from a previous build's params.json beside the script, so a rebuild keeps its values."""
    saved = script.parent / "params.json"
    if not saved.exists():
        return defaults
    print(f"starting from {saved}")
    values = json.loads(saved.read_text(encoding="utf-8"))
    return {**defaults, **{k: v for k, v in values.items() if k in defaults}}


def as_pieces(result, label: str) -> dict:
    pieces = result if isinstance(result, dict) else {"part": result}
    if not pieces:
        raise SystemExit(f"{label}() returned nothing")
    for name, shape in pieces.items():
        if not re.fullmatch(r"[A-Za-z0-9_-]+", name):
            raise SystemExit(f"{label}(): piece name {name!r} must be letters, digits, _ or -")
        volume = getattr(shape, "volume", 0) or 0
        if volume <= 0:
            raise SystemExit(f"{label}(): piece {name!r} has no volume; extrude 2D shapes before returning them")
    return pieces


# --------------------------------------------------------------------------- analysis


def export_piece(shape, name: str, out: Path) -> trimesh.Trimesh:
    """Drop the piece onto the bed, write STL and STEP, and load the STL as a slicer would."""
    from build123d import Pos, export_step, export_stl

    z_min = shape.bounding_box().min.Z
    if abs(z_min) > 1e-6:
        shape = Pos(0, 0, -z_min) * shape
    (out / "stl").mkdir(parents=True, exist_ok=True)
    (out / "step").mkdir(parents=True, exist_ok=True)
    stl = out / "stl" / f"{name}.stl"
    export_stl(shape, stl, tolerance=0.01, angular_tolerance=0.2)
    export_step(shape, out / "step" / f"{name}.step")
    mesh = trimesh.load_mesh(stl, process=True)
    mesh.metadata["z_shift"] = -z_min
    return mesh


def wall_thickness(mesh: trimesh.Trimesh, max_samples=20000) -> tuple[np.ndarray, np.ndarray]:
    """Cast a ray inward from face centers; the first hit is the local wall thickness.
    Returns (sampled face ids, thickness per sample, NaN where the ray escaped)."""
    rng = np.random.default_rng(0)
    faces = np.arange(len(mesh.faces))
    if len(faces) > max_samples:
        faces = rng.choice(faces, max_samples, replace=False, p=mesh.area_faces / mesh.area)
    normals = mesh.face_normals[faces]
    origins = mesh.triangles_center[faces] - normals * 1e-4
    hits, rays, _ = mesh.ray.intersects_location(origins, -normals, multiple_hits=False)
    thickness = np.full(len(faces), np.nan)
    thickness[rays] = np.linalg.norm(hits - origins[rays], axis=1)
    return faces, thickness


def analyze(mesh: trimesh.Trimesh, printer: str) -> dict:
    _, bed_x, bed_y, max_z = PRINTERS[printer]
    size = mesh.extents
    normals, areas, centers = mesh.face_normals, mesh.area_faces, mesh.triangles_center
    on_bed = (centers[:, 2] < 0.01) & (normals[:, 2] < -0.999)
    down = (normals[:, 2] < -OVERHANG_COS) & ~on_bed
    ceiling = down & (normals[:, 2] < -0.999)
    faces, thick = wall_thickness(mesh)
    thin_faces = faces[thick < MIN_WALL_MM]
    sampled_area = areas[faces].sum()
    thin_area = areas[thin_faces].sum() / sampled_area * mesh.area if sampled_area else 0.0
    contact = float(areas[on_bed].sum())
    # Tipping risk comes from the spread of the contact, not its area: a ring stands fine.
    contact_pts = mesh.triangles[on_bed].reshape(-1, 3)[:, :2]
    spread = MultiPoint(contact_pts).convex_hull.area if len(contact_pts) >= 3 else 0.0
    footprint = float(size[0] * size[1])
    fits = (size[0] <= bed_x - 10 and size[1] <= bed_y - 10 and size[2] <= max_z) or \
           (size[1] <= bed_x - 10 and size[0] <= bed_y - 10 and size[2] <= max_z)

    warnings = []
    if not mesh.is_watertight or not mesh.is_winding_consistent:
        warnings.append("mesh is not watertight")
    if mesh.body_count > 1:
        warnings.append(f"{mesh.body_count} separate bodies; return them as named pieces or join them")
    if not fits:
        warnings.append(f"does not fit the {printer} bed ({bed_x} x {bed_y} x {max_z} mm); split it")
    if down.any() and areas[down].sum() > OVERHANG_WARN_MM2:
        warnings.append(f"{areas[down].sum():.0f} mm2 of overhang/ceiling (red in preview); reorient, chamfer, or plan supports")
    if thin_area > 1.0:
        warnings.append(f"{thin_area:.0f} mm2 thinner than {MIN_WALL_MM} mm (orange in preview)")
    if spread < 0.15 * footprint or contact < 30:
        warnings.append(f"small bed contact ({contact:.0f} mm2); consider a brim or another orientation")
    if abs(mesh.metadata.get("z_shift", 0)) > 1e-6:
        warnings.append(f"moved {mesh.metadata['z_shift']:+.2f} mm in Z to sit on the bed; model in print orientation")

    finite = thick[np.isfinite(thick)]
    return {
        "size_mm": [round(float(v), 3) for v in size],
        "volume_mm3": round(float(mesh.volume), 1),
        "solid_g": round(float(mesh.volume) / 1000 * PETG_DENSITY, 1),
        "triangles": len(mesh.faces),
        "watertight": bool(mesh.is_watertight and mesh.is_winding_consistent),
        "bodies": int(mesh.body_count),
        "fits_bed": bool(fits),
        "bed_contact_mm2": round(contact, 1),
        "overhang_mm2": round(float(areas[down & ~ceiling].sum()), 1),
        "ceiling_mm2": round(float(areas[ceiling].sum()), 1),
        "thin_mm2": round(float(thin_area), 1),
        "min_wall_mm": round(float(finite.min()), 3) if finite.size else None,
        "warnings": warnings,
        "_down": down,
        "_thin": thin_faces,
    }


def check_expect(expected: dict, results: dict, tol: float) -> list[dict]:
    """Numbers are checked against a built-in measurement (size_x, size_y, size_z, volume_mm3,
    prefixed with '<piece>.' when there are several pieces); (measured, expected) pairs are
    measurements the script took from its own geometry."""
    axes = {"size_x": 0, "size_y": 1, "size_z": 2}
    checks = []
    for key, want in expected.items():
        if isinstance(want, tuple):
            got, want = want
            source = "script"
        else:
            piece, _, metric = key.rpartition(".")
            piece = piece or next(iter(results))
            if piece not in results or (metric not in axes and metric != "volume_mm3"):
                raise SystemExit(f"expect(): unknown measurement {key!r}")
            r = results[piece]
            got = r["volume_mm3"] if metric == "volume_mm3" else r["size_mm"][axes[metric]]
            source = "mesh"
        limit = max(tol, abs(want) * 0.01) if key.endswith("volume_mm3") else tol
        checks.append({"check": key, "expected": round(float(want), 3), "measured": round(float(got), 3),
                       "source": source, "ok": abs(float(got) - float(want)) <= limit})
    return checks


# --------------------------------------------------------------------------- preview

VIEWS = {  # rotation matrices: rows are the screen x, screen y, and toward-viewer axes
    "iso": None,
    "top": np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1]]),
    "front": np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]]),
    "side": np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0]]),
}


def iso_matrix() -> np.ndarray:
    az, el = np.radians(-45), np.radians(35.264)
    rz = np.array([[np.cos(az), -np.sin(az), 0], [np.sin(az), np.cos(az), 0], [0, 0, 1]])
    rx = np.array([[1, 0, 0], [0, np.cos(el - np.pi / 2), -np.sin(el - np.pi / 2)],
                   [0, np.sin(el - np.pi / 2), np.cos(el - np.pi / 2)]])
    return rx @ rz


def draw_view(ax, mesh, result, view: str) -> None:
    from matplotlib.collections import PolyCollection

    rot = iso_matrix() if view == "iso" else VIEWS[view]
    pts = mesh.vertices @ rot.T
    normals = mesh.face_normals @ rot.T
    visible = normals[:, 2] > 1e-6
    order = np.argsort(pts[mesh.faces].mean(axis=1)[:, 2])
    order = order[visible[order]]
    light = np.array([-0.4, 0.5, 0.77])
    shade = 0.35 + 0.65 * np.clip(normals @ light, 0, 1)
    depth = pts[mesh.faces].mean(axis=1)[:, 2]
    span = np.ptp(depth) or 1.0
    shade *= 0.7 + 0.3 * (depth - depth.min()) / span  # nearer faces lighter, so raised detail reads in flat views
    base = np.tile([0.55, 0.65, 0.78], (len(mesh.faces), 1))
    base[result["_down"]] = [0.9, 0.25, 0.25]
    base[result["_thin"]] = [0.98, 0.6, 0.15]
    colors = np.clip(base * shade[:, None], 0, 1)
    ax.add_collection(PolyCollection(pts[mesh.faces[order]][:, :, :2], facecolors=colors[order],
                                     edgecolors="face", linewidths=0.1))
    ax.autoscale_view()
    ax.set_aspect("equal")
    if view == "iso":
        ax.set_axis_off()
    else:
        ax.grid(True, lw=0.3, alpha=0.5)
        ax.tick_params(labelsize=7)


def draw_section(ax, mesh, axis: int) -> str:
    """Cut through the middle of the piece and fill the solid regions (even-odd)."""
    normal = np.eye(3)[axis]
    origin = mesh.bounds.mean(axis=0)
    segs = trimesh.intersections.mesh_plane(mesh, normal, origin)
    keep = [0, 2] if axis == 1 else [0, 1]
    segs = np.round(segs[:, :, keep], 4)  # neighboring triangles cut a shared edge with float noise
    lines = [LineString(s) for s in segs if not np.array_equal(s[0], s[1])]
    region = None
    for poly in polygonize(unary_union(lines)) if lines else []:
        ring = Polygon(poly.exterior)  # nested outlines alternate solid and hole
        region = ring if region is None else region.symmetric_difference(ring)
    for geom in getattr(region, "geoms", [region] if region is not None else []):
        x, y = geom.exterior.xy
        ax.fill(x, y, color="#4a6fa5", lw=0)
        for hole in geom.interiors:
            hx, hy = hole.xy
            ax.fill(hx, hy, color="white", lw=0)
    ax.set_aspect("equal")
    ax.grid(True, lw=0.3, alpha=0.5)
    ax.tick_params(labelsize=7)
    label = "XZ" if axis == 1 else "XY"
    return f"section {label} at {'y' if axis == 1 else 'z'}={origin[axis]:.1f}"


def write_preview(path: Path, meshes: dict, results: dict) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    rows = len(meshes)
    fig, axes = plt.subplots(rows, 6, figsize=(24, 4.2 * rows), squeeze=False)
    for row, (name, mesh) in zip(axes, meshes.items()):
        r = results[name]
        x, y, z = r["size_mm"]
        for ax, view in zip(row, VIEWS):
            draw_view(ax, mesh, r, view)
            ax.set_title(view, fontsize=9)
        row[0].set_title(f"{'! ' if r['warnings'] else ''}{name}: {x:.1f} x {y:.1f} x {z:.1f} mm", fontsize=10,
                         color="#b00020" if r["warnings"] else "black")
        row[4].set_title(draw_section(row[4], mesh, 1), fontsize=9)
        row[5].set_title(draw_section(row[5], mesh, 2), fontsize=9)
    fig.text(0.01, 0.005, "red: overhang or ceiling past 45 deg    orange: wall under "
             f"{MIN_WALL_MM} mm    axes in mm", fontsize=8)
    fig.tight_layout(rect=(0, 0.015, 1, 1))
    fig.savefig(path, dpi=110)
    plt.close(fig)


# --------------------------------------------------------------------------- 3MF


def write_3mf(path: Path, meshes: dict) -> None:
    """Minimal 3MF core document: one object per piece, laid out in a row."""
    objs, items, x = io.StringIO(), io.StringIO(), 5.0
    for oid, (name, mesh) in enumerate(meshes.items(), start=1):
        lo = mesh.bounds[0]
        objs.write(f'<object id="{oid}" type="model" name="{name}"><mesh><vertices>')
        objs.write("".join(f'<vertex x="{a:.4f}" y="{b:.4f}" z="{c:.4f}"/>' for a, b, c in mesh.vertices - lo))
        objs.write("</vertices><triangles>")
        objs.write("".join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in mesh.faces))
        objs.write("</triangles></mesh></object>")
        items.write(f'<item objectid="{oid}" transform="1 0 0 0 1 0 0 0 1 {x:.3f} 5 0"/>')
        x += mesh.extents[0] + 5
    model_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<model unit="millimeter" xml:lang="en-US" '
        'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">'
        '<metadata name="Application">print-part</metadata>'
        f"<resources>{objs.getvalue()}</resources><build>{items.getvalue()}</build></model>"
    )
    content_types = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>'
        "</Types>"
    )
    rels = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Target="/3D/3dmodel.model" Id="rel0" '
        'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>'
    )
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types)
        zf.writestr("_rels/.rels", rels)
        zf.writestr("3D/3dmodel.model", model_xml)


# --------------------------------------------------------------------------- Bambu Studio


def find_bambu_studio(explicit: str | None) -> Path | None:
    for cand in [explicit, os.environ.get("BAMBU_STUDIO"), shutil.which("bambu-studio"), *BAMBU_STUDIO_CANDIDATES]:
        if cand and Path(cand).is_file():
            return Path(cand)
    return None


def profiles_dir(exe: Path) -> Path | None:
    for cand in (exe.parent.parent / "Resources" / "profiles" / "BBL",  # macOS bundle
                 exe.parent / "resources" / "profiles" / "BBL",  # Windows
                 exe.parent.parent / "share" / "BambuStudio" / "profiles" / "BBL"):  # Linux
        if cand.is_dir():
            return cand
    return None


_PRESET_FILES: dict[tuple[Path, str], dict[str, Path]] = {}


def resolve_preset(root: Path, kind: str, name: str) -> dict:
    """Flatten a system preset and its `inherits` chain into one config dict."""
    if (root, kind) not in _PRESET_FILES:
        index = _PRESET_FILES[(root, kind)] = {}
        for f in (root / kind).rglob("*.json"):
            try:
                index[json.loads(f.read_text(encoding="utf-8")).get("name")] = f
            except (json.JSONDecodeError, UnicodeDecodeError):
                continue
    index = _PRESET_FILES[(root, kind)]
    if name not in index:
        close = difflib.get_close_matches(name, [n for n in index if n], n=5, cutoff=0.4)
        raise KeyError(f"no Bambu {kind} preset named {name!r}" + (f"; close: {close}" if close else ""))
    data = json.loads(index[name].read_text(encoding="utf-8"))
    parent = data.get("inherits")
    merged = resolve_preset(root, kind, parent) if parent else {}
    merged.update(data)
    merged.pop("inherits", None)
    merged["name"] = name
    return merged


def default_filament(root: Path, machine_name: str) -> str:
    """The DEFAULT_MATERIAL preset that lists this machine as compatible; Bambu's naming varies by printer."""
    for f in sorted((root / "filament").rglob(f"{DEFAULT_MATERIAL} @*.json")):
        data = json.loads(f.read_text(encoding="utf-8"))
        if machine_name in data.get("compatible_printers", []):
            return data["name"]
    raise KeyError(f"no {DEFAULT_MATERIAL} preset for {machine_name}; pass --filament")


def run_bambu(exe: Path, out: Path, argv: list[str]) -> None:
    run = subprocess.run([str(exe), *argv, "--outputdir", str(out)], capture_output=True, text=True, timeout=900)
    result_file = out / "result.json"
    result = json.loads(result_file.read_text()) if result_file.exists() else {}
    result_file.unlink(missing_ok=True)
    for stray in out.glob("plate_*.gcode"):  # the CLI also drops raw G-code next to the 3MF
        stray.unlink()
    if run.returncode != 0 or result.get("return_code", 0) != 0:
        tail = (run.stdout + run.stderr).strip().splitlines()[-15:]
        raise RuntimeError(f"Bambu Studio exited {run.returncode}: {result.get('error_string', '')}\n" + "\n".join(tail))


def bambu_project(exe: Path, stls: list[Path], out: Path, args) -> dict:
    """Arrange the pieces into a Bambu Studio project, then optionally slice it."""
    root = profiles_dir(exe)
    if root is None:
        raise RuntimeError(f"no Bambu profiles found next to {exe}")
    machine_name = PRINTERS[args.printer][0]
    machine = resolve_preset(root, "machine", machine_name)
    process = resolve_preset(root, "process", machine["default_print_profile"])
    filament = resolve_preset(root, "filament", args.filament or default_filament(root, machine_name))
    process["layer_height"] = f"{args.layer_height:g}"
    # The CLI otherwise falls back to the Cool Plate, which rejects PETG, ASA, and TPU.
    model = resolve_preset(root, "machine", machine["printer_model"])
    process["curr_bed_type"] = model.get("default_bed_type", "Textured PEI Plate")
    process["wall_loops"] = str(args.walls)
    process["sparse_infill_density"] = f"{args.infill}%"
    if args.supports:
        process["enable_support"] = "1"
        process["support_type"] = "tree(auto)"
    project = out / f"{args.printer}.3mf"
    with tempfile.TemporaryDirectory() as tmp:
        cfg = {}
        for key, data in (("machine", machine), ("process", process), ("filament", filament)):
            cfg[key] = Path(tmp) / f"{key}.json"
            cfg[key].write_text(json.dumps(data), encoding="utf-8")
        run_bambu(exe, out, ["--arrange", "1", "--orient", "0",
                             "--load-settings", f"{cfg['machine']};{cfg['process']}",
                             "--load-filaments", str(cfg["filament"]),
                             "--export-3mf", project.name, *map(str, stls)])
    info = {"project": str(project), "machine": machine_name, "process": machine["default_print_profile"],
            "filament": filament["name"], "plate": process["curr_bed_type"]}
    if args.slice:
        # Slicing the saved project (not the STLs) keeps the plate layout identical.
        sliced = out / f"{args.printer}.gcode.3mf"
        run_bambu(exe, out, ["--slice", "0", "--export-3mf", sliced.name, str(project)])
        set_printer_model_id(sliced, model.get("model_id", ""))
        info["sliced"] = str(sliced)
        info["plates"] = inspect_gcode_3mf(sliced)
    return info


def set_printer_model_id(path: Path, model_id: str) -> None:
    """The CLI leaves printer_model_id blank; the printer and Bambu Studio use it to match the target."""
    if not model_id:
        return
    tmp = path.with_suffix(".tmp")
    with zipfile.ZipFile(path) as src, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as dst:
        for item in src.infolist():
            data = src.read(item.filename)
            if item.filename == "Metadata/slice_info.config":
                data = data.replace(b'key="printer_model_id" value=""', f'key="printer_model_id" value="{model_id}"'.encode())
            dst.writestr(item, data)
    tmp.replace(path)


def inspect_gcode_3mf(path: Path) -> list[dict]:
    plates = []
    with zipfile.ZipFile(path) as zf:
        for gname in sorted(n for n in zf.namelist() if re.fullmatch(r"Metadata/plate_\d+\.gcode", n)):
            gcode = zf.read(gname).decode("utf-8", "replace")
            head = gcode[:20000]
            layers = re.search(r"; total layer number: (\d+)", head)
            height = re.search(r"; max_z_height: ([\d.]+)", head)
            time = re.search(r"; model printing time: ([^;\n]+)", head) or re.search(r"estimated printing time[^=]*= ([^\n]+)", gcode)
            weight = re.search(r"; total filament weight \[g\] : ([\d.,]+)", head)
            plates.append({
                "plate": int(re.search(r"\d+", gname.rsplit("/", 1)[1]).group()),
                "layers": int(layers.group(1)) if layers else None,
                "max_z_mm": float(height.group(1)) if height else None,
                "time": time.group(1).strip() if time else None,
                "filament_g": weight.group(1) if weight else None,
            })
    return plates


# --------------------------------------------------------------------------- CLI


def build_set(label: str, pieces: dict, out: Path, args, expected: dict | None) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    meshes = {name: export_piece(shape, name, out) for name, shape in pieces.items()}
    results = {name: analyze(mesh, args.printer) for name, mesh in meshes.items()}
    write_preview(out / "preview.png", meshes, results)
    write_3mf(out / "part.3mf", meshes)
    report = {"pieces": {n: {k: v for k, v in r.items() if not k.startswith("_")} for n, r in results.items()}}
    if expected:
        report["checks"] = check_expect(expected, report["pieces"], args.tol)
    if not args.no_bambu:
        exe = find_bambu_studio(args.bambu_studio)
        if exe is None:
            report["bambu"] = {"error": "Bambu Studio not found; use part.3mf or the STLs"}
        else:
            try:
                report["bambu"] = bambu_project(exe, [out / "stl" / f"{n}.stl" for n in meshes], out, args)
            except (RuntimeError, KeyError, subprocess.TimeoutExpired) as exc:
                report["bambu"] = {"error": str(exc)}
    (out / "report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print_summary(label, out, report)
    return report


def print_summary(label: str, out: Path, report: dict) -> None:
    print(f"\n{label}: {out}")
    print(f"  {'piece':<16} {'size mm (x y z)':<24} {'solid g':>7} {'overhang':>9} {'min wall':>9}  ok")
    for name, r in report["pieces"].items():
        size = " x ".join(f"{v:.1f}" for v in r["size_mm"])
        wall = f"{r['min_wall_mm']:.2f}" if r["min_wall_mm"] is not None else "-"
        overhang = r["overhang_mm2"] + r["ceiling_mm2"]
        print(f"  {name:<16} {size:<24} {r['solid_g']:>7.1f} {overhang:>7.0f}mm2 {wall:>9}  {'!' if r['warnings'] else 'y'}")
        for w in r["warnings"]:
            print(f"    ! {w}")
    for c in report.get("checks", []):
        print(f"  check {c['check']}: expected {c['expected']}, measured {c['measured']} ({c['source']})"
              f"  {'ok' if c['ok'] else 'FAIL'}")
    bambu = report.get("bambu", {})
    if bambu.get("error"):
        print(f"  Bambu export failed: {bambu['error']}")
    for plate in bambu.get("plates", []):
        print(f"  plate {plate['plate']}: {plate['layers']} layers, {plate['max_z_mm']} mm, "
              f"{plate['time']}, {plate['filament_g']} g")


def parse_args(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("script", type=Path, help="part script (.py)")
    p.add_argument("--set", action="append", default=[], metavar="KEY=VALUE", help="override a PARAMS value")
    p.add_argument("-o", "--out", type=Path, help="output directory (default ./print-part/<script name>)")
    p.add_argument("--printer", choices=PRINTERS, default="p2s")
    p.add_argument("--filament", help="Bambu filament preset name (default: the printer's Bambu PETG Basic)")
    p.add_argument("--layer-height", type=float, default=0.2)
    p.add_argument("--walls", type=int, default=3, help="wall loops (perimeters)")
    p.add_argument("--infill", type=int, default=15, help="sparse infill percent")
    p.add_argument("--supports", action="store_true", help="enable tree supports")
    p.add_argument("--tol", type=float, default=DEFAULT_TOL_MM, help="tolerance for expect() checks, mm")
    p.add_argument("--slice", action="store_true", help="slice with Bambu Studio")
    p.add_argument("--no-bambu", action="store_true", help="skip the Bambu Studio project export")
    p.add_argument("--bambu-studio", help="path to the Bambu Studio executable")
    return p.parse_args(argv)


def main(argv=None) -> int:
    args = parse_args(argv)
    script = args.script.resolve()
    module = load_script(script)
    params = resolve_params(saved_params(script, module.PARAMS), args.set)
    p = SimpleNamespace(**params)
    out = (args.out or Path("print-part") / script.stem).resolve()
    out.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(script, out / "source.py")
    (out / "params.json").write_text(json.dumps(params, indent=2), encoding="utf-8")

    pieces = as_pieces(module.build(p), "build")
    expected = module.expect(p, pieces) if callable(getattr(module, "expect", None)) else None
    reports = [build_set("part", pieces, out, args, expected)]
    if callable(getattr(module, "coupon", None)):
        reports.append(build_set("coupon", as_pieces(module.coupon(p), "coupon"), out / "coupon", args, None))

    failed = any(
        not r["watertight"] or not r["fits_bed"] for rep in reports for r in rep["pieces"].values()
    ) or any(not c["ok"] for rep in reports for c in rep.get("checks", [])) or any(
        rep.get("bambu", {}).get("error") for rep in reports)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
