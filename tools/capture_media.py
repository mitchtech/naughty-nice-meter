#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["playwright>=1.48"]
# ///
"""Regenerate the web-interface screenshots and the needle-sweep GIF in docs/images/, each in a
light and a dark (-dark) version.

Starts tools/web_ui_mock.py, drives it with the installed Google Chrome (no browser download),
and assembles the GIF with ffmpeg.

    uv run tools/capture_media.py
"""

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "images"
PORT = 8799
BASE = f"http://127.0.0.1:{PORT}"


def wait_for_server():
    for _ in range(50):
        try:
            urllib.request.urlopen(BASE + "/api/state", timeout=1)
            return
        except OSError:
            time.sleep(0.1)
    sys.exit("mock server did not start")


def sweep_values():
    """Niceness values for one loop: up to Super Nice, down to Coal, back to OK."""
    return list(range(11)) + list(range(9, -11, -1)) + list(range(-9, 1))


def capture(browser, scheme, suffix):
    """Every page in one color scheme; file names get the suffix (dark: -dark)."""
    def new_page(**kw):
        return browser.new_page(color_scheme=scheme, **kw)

    page = new_page(viewport={"width": 1100, "height": 900})
    page.goto(BASE + "/")
    page.wait_for_timeout(1500)
    page.screenshot(path=OUT / f"web-ui-desktop{suffix}.png", full_page=True)
    # Settings with every section open.
    page.evaluate("document.querySelectorAll('details').forEach(d => d.open = true)")
    page.locator("section.card", has=page.locator("h2", has_text="Settings")).screenshot(
        path=OUT / f"web-ui-settings{suffix}.png")
    page.close()

    page = new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2)
    page.goto(BASE + "/")
    page.wait_for_timeout(1500)
    page.screenshot(path=OUT / f"web-ui-phone{suffix}.png")
    page.close()

    # Wi-Fi setup, as a phone sees it on the setup network: network list, then the hand-off.
    page = new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2)
    page.goto(BASE + "/setup")
    page.get_by_text("Whoville Home").click()
    page.fill("#psk", "correct-horse-battery")
    page.screenshot(path=OUT / f"setup-wifi{suffix}.png")
    page.click("#go")
    page.wait_for_selector("#done:not(.hide)")
    page.screenshot(path=OUT / f"setup-joining{suffix}.png")
    page.close()

    page = new_page(viewport={"width": 1280, "height": 720})
    page.goto(BASE + "/view")
    page.wait_for_timeout(1500)
    page.screenshot(path=OUT / f"web-ui-view{suffix}.png")

    # Needle sweep: draw each frame without the CSS transition, so frames are exact.
    page.set_viewport_size({"width": 720, "height": 560})
    page.add_style_tag(content="#needle{transition:none!important} header,footer{display:none}")
    card = page.locator("section.card").first
    with tempfile.TemporaryDirectory() as tmp:
        for i, n in enumerate(sweep_values()):
            page.evaluate("n => render(Object.assign({}, state, {n}))", n)
            card.screenshot(path=f"{tmp}/f{i:03d}.png")
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", "8", "-i", f"{tmp}/f%03d.png",
                        "-vf", ("scale=640:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=96[p];"
                                "[b][p]paletteuse=dither=bayer:bayer_scale=4"),
                        "-loop", "0", str(OUT / f"needle-sweep{suffix}.gif")], check=True)
    page.close()


def main():
    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg is required for the GIF")
    OUT.mkdir(parents=True, exist_ok=True)
    mock = subprocess.Popen([sys.executable, str(ROOT / "tools" / "web_ui_mock.py"),
                             "--port", str(PORT), "--niceness", "4"])
    try:
        wait_for_server()
        with sync_playwright() as p:
            browser = p.chromium.launch(channel="chrome")
            for scheme, suffix in (("light", ""), ("dark", "-dark")):
                capture(browser, scheme, suffix)
            # Wiring diagram as PNG, for listing sites that take no SVG.
            page = browser.new_page(viewport={"width": 760, "height": 600}, device_scale_factor=2)
            page.goto(BASE + "/repo/docs/diagrams/wiring.svg")
            page.screenshot(path=OUT / "wiring.png")
            page.close()
            browser.close()
    finally:
        mock.terminate()
    names = ["web-ui-desktop.png", "web-ui-settings.png", "web-ui-phone.png", "web-ui-view.png", "setup-wifi.png", "setup-joining.png",
             "needle-sweep.gif"]
    for f in names + [n.replace(".", "-dark.") for n in names] + ["wiring.png"]:
        print(f"{f}: {(OUT / f).stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
