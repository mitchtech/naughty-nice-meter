#!/usr/bin/env python3
"""Assemble the GitHub Pages site into _site/.

- site/*: the landing page and its assets
- docs/images and docs/diagrams: copied to assets/
- demo/ and demo/view/: the gauge's real web page (components/nice_web/index.html) with
  site/demo-shim.js standing in for the device API
- firmware/: copied from --firmware DIR when given (the esphome/build-action output: manifest.json
  and the .bin files), so the install button and the update entity can find them

    python3 tools/build_site.py [--firmware DIR] [--out _site]
"""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--firmware", type=Path, help="folder with manifest.json and the firmware .bin files")
    ap.add_argument("--out", type=Path, default=ROOT / "_site")
    args = ap.parse_args()
    out = args.out
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(ROOT / "site", out)
    assets = out / "assets"
    shutil.copytree(ROOT / "docs" / "images", assets / "images")
    (assets / "diagrams").mkdir(parents=True)
    for f in (ROOT / "docs" / "diagrams").glob("*.svg"):
        shutil.copy(f, assets / "diagrams" / f.name)

    page = (ROOT / "components" / "nice_web" / "index.html").read_text()
    marker = '<script>\n"use strict";'
    if page.count(marker) != 1:
        raise SystemExit("could not find the page script in index.html")
    for sub, shim in (("demo", "../demo-shim.js"), ("demo/view", "../../demo-shim.js")):
        d = out / sub
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(page.replace(marker, f'<script src="{shim}"></script>\n{marker}'))

    if args.firmware:
        if not (args.firmware / "manifest.json").is_file():
            raise SystemExit(f"no manifest.json in {args.firmware}")
        shutil.copytree(args.firmware, out / "firmware")
    (out / ".nojekyll").write_text("")
    print(f"site written to {out}")


if __name__ == "__main__":
    main()
