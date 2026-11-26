# /// script
# requires-python = ">=3.10,<3.13"
# dependencies = ["trimesh>=4.4", "numpy>=1.26", "shapely>=2.0", "matplotlib>=3.8", "rtree>=1.2"]
# ///
"""Turn the per-color STLs from meter.py builds into one multicolor Bambu Studio project per variant.

Each multicolor piece (housing, face, roof) becomes ONE object whose color bodies are parts with
their own filament, so it loads as a single object, not a pile of loose letters and stripes.
Single-color pieces get their filament too. Every piece group goes on its own plate.

    uv run hardware/cad/multicolor.py whoville --src whoville-small --slice

reads hardware/whoville-small/ and hardware/whoville-small-face/, writes
hardware/whoville-small-multicolor/. --slice also slices to verify and reports per plate.

AMS slots: 1 white, 2 black, 3 red, 4 green (Bambu PETG Basic).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import tempfile
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import print_part as pp  # noqa: E402  (reuse its Bambu preset and slicing helpers)

# Build folders (whoville-small/, whoville-small-face/, ...) sit in hardware/, beside cad/.
HERE = Path(__file__).resolve().parent.parent
SLOTS = {"white": 1, "black": 2, "red": 3, "green": 4}
COLORS = ["#FFFFFF", "#161616", "#C12E1F", "#00AE42"]

# plate -> object name -> list of (stl piece, color). Several pieces in one object become parts.
LAYOUT = {
    "vu": [
        ("housing", {"housing": [("vu/housing", "black"), ("vu/housing_white", "white")]}),
        ("face", {"face": [("vu-face/face", "white"), ("vu-face/face_black", "black"),
                           ("vu-face/face_red", "red"), ("vu-face/face_green", "green")]}),
        ("panel, cap, needle", {"back_panel": [("vu/back_panel", "black")], "cap": [("vu/cap", "black")],
                                "needle": [("vu/needle", "black")]}),
        ("stand", {"stand": [("vu/stand", "black")]}),
    ],
    "whoville": [
        ("housing", {"housing": [("whoville/housing", "green"), ("whoville/housing_red", "red"),
                                 ("whoville/housing_white", "white")]}),
        ("face", {"face": [("whoville-face/face", "white"), ("whoville-face/face_black", "black"),
                           ("whoville-face/face_red", "red"), ("whoville-face/face_green", "green")]}),
        ("roof and needle", {"roof": [("whoville/roof", "red")], "needle": [("whoville/needle", "red")]}),
        ("back panel", {"back_panel": [("whoville/back_panel", "green")]}),
        ("stand, snow cap, spire", {"stand": [("whoville/stand", "white")], "roof_snow": [("whoville/roof_snow", "white")],
                                    "spire": [("whoville/spire", "white")]}),
    ],
}


def assemble_list(variant: str, src: str) -> dict:
    plates = []
    index = 1  # assemble_index 0 means "do not merge"
    for plate_name, objects in LAYOUT[variant]:
        items = []
        for obj_pieces in objects.values():
            for piece, color in obj_pieces:
                folder, name = piece.split("/")
                folder = src + folder[len(variant):]  # whoville-face -> <src>-face
                # pos_* is a plain translation of the STL's own coordinates. The pieces of one
                # object share coordinates, so the same shift keeps the colors registered.
                items.append({"path": str(HERE / folder / "stl" / f"{name}.stl"), "count": 1,
                              "filaments": [SLOTS[color]], "assemble_index": [index],
                              "pos_x": [128.0], "pos_y": [128.0], "pos_z": [0.0]})
            index += 1
        plates.append({"plate_name": plate_name, "need_arrange": True, "objects": items})
    return {"plates": plates}


def object_extruder(m: re.Match) -> bytes:
    """Bambu ignores the filament of an object's only part and falls back to the object's own
    filament (slot 1 if unset), so give every object its first part's filament."""
    obj = m.group(0)
    if re.search(rb'^\s*<object[^>]*>\s*<metadata key="name"[^>]*/>\s*<metadata key="extruder"', obj):
        return obj
    first = re.search(rb'<part .*?key="extruder" value="(\d+)"', obj, re.S)
    if not first:
        return obj
    return re.sub(rb'(<metadata key="name" value="[^"]*"/>)', rb'\1\n    <metadata key="extruder" value="' + first.group(1) + rb'"/>',
                  obj, count=1)


def finish_project(project: Path, variant: str) -> None:
    """Give the 4 filament slots their colors (the presets all default to one color) and name the
    merged objects (the CLI calls them assemble_1, assemble_2, ...)."""
    names = [name for _, objects in LAYOUT[variant] for name in objects]
    tmp = project.with_suffix(".tmp")
    with zipfile.ZipFile(project) as src, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as dst:
        for item in src.infolist():
            data = src.read(item.filename)
            if item.filename == "Metadata/project_settings.config":
                cfg = json.loads(data)
                cfg["filament_colour"] = COLORS
                data = json.dumps(cfg, indent=4).encode()
            elif item.filename.endswith((".config", ".model")):
                data = re.sub(rb'"assemble_(\d+)"', lambda m: f'"{names[int(m.group(1)) - 1]}"'.encode(), data)
                if item.filename == "Metadata/model_settings.config":
                    data = re.sub(rb"<object .*?</object>", object_extruder, data, flags=re.S)
            dst.writestr(item, data)
    tmp.replace(project)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("variant", choices=LAYOUT)
    ap.add_argument("--src", help="build folder name if not the variant name, e.g. whoville-small "
                                  "(reads <src>/ and <src>-face/, writes <src>-multicolor/)")
    ap.add_argument("--printer", default="p2s", choices=pp.PRINTERS)
    ap.add_argument("--slice", action="store_true")
    ap.add_argument("--root", type=Path, help="folder holding the build folders (default: hardware/)")
    args = ap.parse_args()

    exe = pp.find_bambu_studio(None)
    root = pp.profiles_dir(exe)
    machine_name = pp.PRINTERS[args.printer][0]
    machine = pp.resolve_preset(root, "machine", machine_name)
    process = pp.resolve_preset(root, "process", machine["default_print_profile"])
    filament = pp.resolve_preset(root, "filament", pp.default_filament(root, machine_name))
    model = pp.resolve_preset(root, "machine", machine["printer_model"])
    process["curr_bed_type"] = model.get("default_bed_type", "Textured PEI Plate")
    process["wall_loops"] = "3"
    process["sparse_infill_density"] = "15%"

    global HERE
    if args.root:
        HERE = args.root.resolve()
    src = args.src or args.variant
    out = HERE / f"{src}-multicolor"
    out.mkdir(exist_ok=True)
    project = out / f"{args.printer}.3mf"
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        cfg = {k: tmp / f"{k}.json" for k in ("machine", "process", "filament", "assemble")}
        cfg["machine"].write_text(json.dumps(machine))
        cfg["process"].write_text(json.dumps(process))
        cfg["filament"].write_text(json.dumps(filament))
        cfg["assemble"].write_text(json.dumps(assemble_list(args.variant, src), indent=2))
        pp.run_bambu(exe, out, ["--arrange", "1", "--orient", "0", "--allow-multicolor-oneplate",
                                "--load-settings", f"{cfg['machine']};{cfg['process']}",
                                "--load-filaments", ";".join([str(cfg["filament"])] * 4),
                                "--load-assemble-list", str(cfg["assemble"]),
                                "--export-3mf", project.name])
    finish_project(project, args.variant)
    print(f"project: {project}")
    if args.slice:
        # Verification only. For single-filament plates the CLI writes the right filament into the
        # G-code but tags the plate as slot 1 in its metadata, which the printer's AMS mapping reads.
        # So report what the G-code uses, then delete the file: slice p2s.3mf in Bambu Studio to print.
        sliced = out / f"{args.printer}.gcode.3mf"
        pp.run_bambu(exe, out, ["--slice", "0", "--export-3mf", sliced.name, str(project)])
        names = {v: k for k, v in SLOTS.items()}
        with zipfile.ZipFile(sliced) as zf:
            info = zf.read("Metadata/slice_info.config").decode()
            for plate in re.findall(r"<plate>.*?</plate>", info, re.S):
                idx = re.search(r'key="index" value="(\d+)"', plate).group(1)
                pred = re.search(r'key="prediction" value="(\d+)"', plate)
                grams = sum(float(g) for g in re.findall(r'used_g="([\d.]+)"', plate))
                gcode = zf.read(f"Metadata/plate_{idx}.gcode").decode("utf-8", "replace")
                used = sorted({int(t) + 1 for t in re.findall(r"^M620 S(\d+)A", gcode, re.M)}) or \
                    [int(re.search(r"^; filament: (\d+)", gcode, re.M).group(1))]
                objs = re.findall(r'<object [^>]*name="([^"]+)"', plate)
                mins = int(pred.group(1)) // 60 if pred else 0
                print(f"  plate {idx}: {mins // 60}h{mins % 60:02d}m {grams:6.1f} g  "
                      f"{'+'.join(names[u] for u in used):24s} {', '.join(objs)}")
        sliced.unlink()
    return 0


if __name__ == "__main__":
    sys.exit(main())
