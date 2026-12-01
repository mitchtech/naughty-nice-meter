#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10,<3.13"
# dependencies = ["build123d>=0.13", "pyvista>=0.44", "numpy>=1.26", "trimesh>=4.4"]
# ///
"""Render the assembled Whoville Nice-O-Meter in its print colors, for the docs and listings.

Builds every piece from hardware/cad/meter.py in assembled coordinates (not print orientation),
sets the needle to an angle, tilts the meter into its stand, and renders with pyvista.

    GRINCHED_FONT=/path/to/GrinchedRegular.otf uv run tools/render_previews.py [--niceness 4]

Writes docs/images/render-front.png, render-three-quarter.png, render-square.png, and render-cutout.png
(three-quarter view with a transparent background, for the project site).
"""

from __future__ import annotations

import argparse
import importlib.util
import math
import os
import tempfile
from pathlib import Path

import numpy as np
import pyvista as pv
from build123d import Pos, Rot, export_stl

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "images"
COLORS = {"green": "#00AE42", "red": "#C12E1F", "white": "#F4F1EA", "black": "#161616"}


def load_meter():
    spec = importlib.util.spec_from_file_location("meter", ROOT / "hardware" / "cad" / "meter.py")
    meter = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(meter)
    return meter


def small_params(meter, font: str):
    """The same values hardware/build.sh passes for the Whoville."""
    p = dict(meter.PARAMS)
    p.update(variant="whoville", needle_len=48.0, face_w=118.0, usb_exit="back", status_led=True,
             led_in=8.05, led_drop=10.67, font_whoville=font)
    return type("P", (), p)


def assembled_pieces(meter, p, niceness: float):
    g = meter.G(p)
    theta = max(-10, min(10, niceness)) * 8.0  # degrees, positive toward SUPER NICE
    h = meter.housing(p, g)
    f = meter.face_pieces(p, g)
    c = meter.cap(p, g)
    # Clockwise seen from the front is a rotation about +Y through the pivot.
    needle = Pos(0, 0, g.pz) * Rot(0, theta, 0) * Pos(0, 0, -g.pz) * meter.needle(p, g)
    top = meter.peak_top(p, g)
    spire = Pos(g.peak_x, g.D / 2, top) * meter.spire(p, g)
    pieces = [
        (h["housing"], "green"), (h.get("housing_red"), "red"), (h.get("housing_white"), "white"),
        (f["face"], "white"), (f.get("face_black"), "black"), (f.get("face_red"), "red"),
        (f.get("face_green"), "green"),
        (c["roof"], "red"), (c["roof_snow"], "white"), (needle, "red"), (spire, "white"),
        (meter.back_panel(p, g), "green"),
    ]
    # The stand is built tilted; put the meter into the same tilted frame.
    th = p.tilt_deg
    y1 = g.D + p.clear_slide
    zt = -(y1 + p.stand_wall) * math.sin(math.radians(th)) - p.stand_base
    frame = lambda s: Pos(0, 0, -zt) * Rot(-th, 0, 0) * s
    out = [(frame(s), col) for s, col in pieces if s is not None]
    out.append((meter.stand(p, g), "white"))
    return out


def to_mesh(shape, tmp: Path, i: int) -> pv.PolyData:
    f = tmp / f"p{i}.stl"
    export_stl(shape, str(f), tolerance=0.05, angular_tolerance=0.2)
    return pv.read(str(f))


def render(meshes, path: Path, view: str, size=(1600, 1200), transparent=False):
    pl = pv.Plotter(off_screen=True, window_size=list(size), lighting="three lights")
    if not transparent:  # a gradient background disables pyvista's transparent screenshot
        pl.set_background("#d9e2e6", top="#f8fafb")
    for mesh, col in meshes:
        pl.add_mesh(mesh, color=COLORS[col], smooth_shading=False, specular=0.1, ambient=0.35, diffuse=0.75)
    pl.enable_anti_aliasing("ssaa")
    # build123d: X right, Y back (front face at Y=0), Z up. The camera looks from -Y.
    b = np.array(pv.merge([m for m, _ in meshes]).bounds)
    cx, cy, cz = (b[0] + b[1]) / 2, (b[2] + b[3]) / 2, (b[4] + b[5]) / 2
    span = max(b[1] - b[0], b[5] - b[4])
    if view == "front":
        pos = (cx, cy - 4 * span, cz + 0.25 * span)
    else:
        pos = (cx + 2.2 * span, cy - 3.6 * span, cz + 0.9 * span)
    pl.camera_position = [pos, (cx, cy, cz), (0, 0, 1)]
    pl.camera.view_angle = 18
    pl.reset_camera_clipping_range()
    pl.camera.zoom(1.0)
    pl.screenshot(str(path), transparent_background=transparent)
    pl.close()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--niceness", type=float, default=7)
    args = ap.parse_args()
    font = os.environ.get("GRINCHED_FONT", "~/Library/Fonts/GrinchedRegular.otf")
    if not Path(os.path.expanduser(font)).is_file():
        raise SystemExit(f"Grinched font not found at {font}; set GRINCHED_FONT")
    meter = load_meter()
    p = small_params(meter, font)
    OUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        meshes = [(to_mesh(s, Path(tmp), i), col) for i, (s, col) in enumerate(assembled_pieces(meter, p, args.niceness))]
    render(meshes, OUT / "render-front.png", "front")
    render(meshes, OUT / "render-three-quarter.png", "three-quarter")
    render(meshes, OUT / "render-square.png", "three-quarter", size=(1400, 1400))
    # No background, for the project site's hero on light and dark pages.
    render(meshes, OUT / "render-cutout.png", "three-quarter", size=(1400, 1400), transparent=True)
    for f in ("render-front.png", "render-three-quarter.png", "render-square.png", "render-cutout.png"):
        print(f"{f}: {(OUT / f).stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
