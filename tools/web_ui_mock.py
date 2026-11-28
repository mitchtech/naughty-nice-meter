#!/usr/bin/env python3
"""A stand-in for the gauge's web server, for screenshots, the site demo, and page development.

Serves components/nice_web/index.html at / and /view with a fake JSON API that behaves like the
device (state, logbook, PIN, nudges, zones, settings). The Wi-Fi setup page (setup.html) is at
/setup, with the captive portal's /config.json scan list and /wifisave. Files under the repository
are served at /repo/<path>.

    python3 tools/web_ui_mock.py [--port 8765] [--pin 1234] [--niceness -3]

Standard library only.
"""

from __future__ import annotations

import argparse
import json
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parent.parent
PAGE = ROOT / "components" / "nice_web" / "index.html"
SETUP_PAGE = ROOT / "components" / "nice_web" / "setup.html"
# What the captive portal's /config.json returns: a placeholder entry, then one per access point.
SCAN = {"mac": "AA:BB:CC:DD:EE:FF", "name": "nice-o-meter",
        "aps": [{}, {"ssid": "Whoville Home", "rssi": -52, "lock": 1},
                {"ssid": "Whoville Home", "rssi": -71, "lock": 1},
                {"ssid": "Mt. Crumpit Guest", "rssi": -66, "lock": 0},
                {"ssid": "Sleigh Garage", "rssi": -79, "lock": 1}]}
ZONES = ["Coal", "Naughty", "OK", "Nice", "Super Nice"]
CENTER = {"Coal": -8, "Naughty": -4, "OK": 0, "Nice": 4, "Super Nice": 8}
TIMEZONES = ["Pacific/Honolulu", "America/Anchorage", "America/Los_Angeles", "America/Phoenix",
             "America/Denver", "America/Chicago", "America/New_York", "America/Halifax",
             "America/Sao_Paulo", "UTC", "Europe/London", "Europe/Paris", "Europe/Helsinki",
             "Asia/Kolkata", "Asia/Tokyo", "Australia/Sydney", "Pacific/Auckland"]
TYPES = {".svg": "image/svg+xml", ".png": "image/png", ".html": "text/html", ".css": "text/css",
         ".js": "text/javascript", ".json": "application/json", ".gif": "image/gif"}


def zone_of(n: float) -> str:
    return "Coal" if n < -6 else "Naughty" if n < -2 else "OK" if n <= 2 else "Nice" if n <= 6 else "Super Nice"


class Gauge:
    """Device state, with a week of believable history in the logbook."""

    def __init__(self, niceness: int, pin: str):
        self.boot = time.time()
        self.state = {"n": niceness, "led": 20, "led_max": 40, "night_start": 22, "night_end": 7,
                      "pulse_coal": 2300, "pulse_center": 1450, "pulse_super": 650, "reset_hour": 0,
                      "daily_reset": False, "hold": False,
                      "tz": "America/New_York", "clock": True, "ha": True, "name": "Nice-O-Meter",
                      "version": "2026.10.2", "release": "1.0.0"}
        self.pin = pin
        now = int(time.time())
        steps = [(-6.8, 0, 2), (-6.2, 2, 1), (-5.5, 3, 1), (-4.9, 4, 0), (-4.1, 2, 1), (-3.6, -1, 0),
                 (-3.0, -3, 0), (-2.4, -1, 1), (-1.8, 1, 1), (-1.1, 4, 1), (-0.6, 2, 0), (-0.2, niceness, 1)]
        self.log = [{"t": now + int(d * 86400), "v": v, "s": s} for d, v, s in steps]

    def snapshot(self, full: bool) -> dict:
        s = dict(self.state, zone=zone_of(self.state["n"]), epoch=int(time.time()),
                 uptime=int(time.time() - self.boot), pin_set=bool(self.pin))
        if full:
            s["timezones"] = TIMEZONES
        return s

    def set(self, key: str, value: str) -> int:
        st = self.state
        try:
            if key in ("niceness", "nudge"):
                v = float(value)
                target = max(-10, min(10, round(st["n"] + v if key == "nudge" else v)))
                if target != st["n"]:
                    st["n"] = target
                    self.log.append({"t": int(time.time()), "v": target, "s": 1})
            elif key == "zone":
                if value not in CENTER:
                    return 400
                return self.set("niceness", str(CENTER[value]))
            elif key == "tz":
                if value not in TIMEZONES:
                    return 400
                st["tz"] = value
            elif key in ("hold", "daily_reset"):
                st[key] = value == "1"
            elif key == "pin":
                self.pin = value
            elif key in ("led", "night_start", "night_end", "pulse_coal", "pulse_center", "pulse_super",
                         "reset_hour"):
                st[key] = int(float(value))
            else:
                return 400
        except ValueError:
            return 400
        return 200


def make_handler(gauge: Gauge):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):  # quiet
            pass

        def send(self, code: int, body: bytes, ctype: str = "application/json"):
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            u = urlparse(self.path)
            if u.path in ("/", "/view"):
                self.send(200, PAGE.read_bytes(), "text/html")
            elif u.path == "/api/state":
                self.send(200, json.dumps(gauge.snapshot("full" in parse_qs(u.query))).encode())
            elif u.path == "/setup":
                self.send(200, SETUP_PAGE.read_bytes(), "text/html")
            elif u.path == "/config.json":
                self.send(200, json.dumps(SCAN).encode())
            elif u.path == "/wifisave":
                self.send(200, b"Saved. Connecting...", "text/plain")
            elif u.path == "/api/log":
                self.send(200, json.dumps(gauge.log[-200:]).encode())
            elif u.path.startswith("/repo/"):
                f = (ROOT / u.path[len("/repo/"):]).resolve()
                if ROOT in f.parents and f.is_file():
                    self.send(200, f.read_bytes(), TYPES.get(f.suffix, "application/octet-stream"))
                else:
                    self.send(404, b"not found", "text/plain")
            else:
                self.send(404, b"not found", "text/plain")

        def do_POST(self):
            if urlparse(self.path).path != "/api/set":
                self.send(404, b"not found", "text/plain")
                return
            form = parse_qs(self.rfile.read(int(self.headers.get("Content-Length", 0))).decode())
            arg = lambda k: form.get(k, [""])[0]
            if gauge.pin and arg("pin") != gauge.pin:
                self.send(401, b'{"error":"pin"}')
                return
            code = gauge.set(arg("key"), arg("value"))
            self.send(code, b'{"ok":true}' if code == 200 else b'{"error":"bad request"}')

    return Handler


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--pin", default="", help="web PIN to require (default: none set)")
    ap.add_argument("--niceness", type=int, default=-3)
    args = ap.parse_args()
    server = ThreadingHTTPServer(("127.0.0.1", args.port), make_handler(Gauge(args.niceness, args.pin)))
    print(f"mock gauge on http://127.0.0.1:{args.port}/")
    server.serve_forever()


if __name__ == "__main__":
    main()
