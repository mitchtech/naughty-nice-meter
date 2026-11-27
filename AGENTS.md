# Agent guide: Nice-O-Meter

The Whoville Naughty-or-Nice Meter: printed parts, ESPHome firmware with a built-in web page, a
Home Assistant package and dashboard, documentation, the GitHub Pages site, and the listings on
Printables, MakerWorld, and Thingiverse. `CLAUDE.md` is a link to this file.

## Layout

| Path | Contents |
|---|---|
| `hardware/cad/meter.py` | The whole design, parametric (build123d). Every dimension is in `PARAMS`. |
| `hardware/cad/multicolor.py` | Merges per-color STLs into the 5-plate Bambu project |
| `hardware/tools/print_part.py` | Build tool (copy of the author's print-part skill) |
| `hardware/build.sh` | Rebuilds every print output |
| `hardware/whoville-small*/` | Build outputs: STL, 3MF, previews, reports, params |
| `firmware/nice-o-meter.yaml` | Public kit: no credentials, captive portal, Improv, API key provisioned by HA, 30-minute provisioning window, no API reboot timeout |
| `firmware/core.yaml` | Shared gauge package (servo, zones, LED, night hours, time zone, PIN) |
| `components/nice_web/` | ESPHome component: web page (`index.html`), Wi-Fi setup page (`setup.html`), JSON API, PIN, logbook |
| `home-assistant/` | Package and stand-alone dashboard |
| `docs/` | Guides; `docs/diagrams/*.mmd` render to SVG; `docs/images/` holds renders and screenshots |
| `tools/` | `web_ui_mock.py`, `capture_media.py`, `render_previews.py`, `render_diagrams.sh` |
| `site/`, `publish/` | GitHub Pages site and listing source (when present) |

## Commands

| Task | Command |
|---|---|
| Compile the firmware from this checkout | `esphome compile firmware/nice-o-meter.yaml -s nice_web_source ../components` |
| Run the web page without hardware | `python3 tools/web_ui_mock.py` then open http://127.0.0.1:8765/ |
| Regenerate screenshots and the GIF | `uv run tools/capture_media.py` (needs Chrome and ffmpeg) |
| Regenerate model renders | `GRINCHED_FONT=... uv run tools/render_previews.py` |
| Regenerate diagrams | `tools/render_diagrams.sh` (needs `mmdc`) |
| Rebuild print files | `GRINCHED_FONT=... hardware/build.sh` (needs uv and Bambu Studio) |
| Lint | `yamllint --strict -c .yamllint.yaml .` and `shellcheck hardware/build.sh` |
| Privacy check (also in CI) | `tools/check_privacy.sh`: private IPs, home paths, 32-hex user IDs, tokens, keys |
| Listing bundles | `publish/listing.yaml` is the source for Printables, MakerWorld, and Thingiverse; the author builds bundles from it with the maker-publish tool into `publish/out/` (gitignored) |

CI (`.github/workflows/ci.yml`) compiles the kit with ESPHome 2026.10.2 and runs both linters.

## Invariants

- **Dial:** angle 0 is straight up, positive is clockwise from the front (toward SUPER NICE).
  Niceness -10..+10 maps to -80..+80 degrees, 8 degrees per step. Zones: `x < -6` Coal, `x < -2`
  Naughty, `x <= 2` OK, `x <= 6` Nice, else Super Nice. Zone picks set -8, -4, 0, 4, 8. Clamp every
  move: the needle clears only about +/-84 degrees and there are no end stops.
- **Pins:** servo GPIO13 (power 3V3 or 5V). LED + GPIO25 (driven high), data GPIO26, - GPIO27
  (driven low), 40 mA drive, brightness capped at 40%. GPIO0 is read as the BOOT button only;
  never drive it or any other strapping pin (0, 2, 5, 12, 15).
- **Web server:** ESPHome's IDF server maps only 200, 204, 400, 401, 404, 409, and 422; any other
  status code is sent as 500. Wrong PIN is 401, lockout is 409.
- **Threading:** HTTP handlers run on the server task. Never touch entities there: validate, then
  `defer()` to the main loop. State and logbook reads go through the mutex-guarded snapshot.
- **PIN:** an empty PIN means open until one is set. It also guards `POST /update`.
- **Entity names** are part of the Home Assistant contract (`number.nice_o_meter_niceness` and so
  on). Renaming one breaks the package, the dashboard, and users' automations.
- **Print files** come from `meter.py` only. Never hand-edit an STL or 3MF; change `PARAMS` and
  rebuild. Keep color changes in the first layers of face-down pieces.

## Rules

- Never commit secrets, local IP addresses (other than ESPHome's `192.168.4.1` setup address),
  Home Assistant user IDs, names of people, or absolute paths from a build machine. Check report
  and params files after a rebuild.
- Never commit the Grinched font. Sliced G-code and STEP files stay out of git; STEP ships in
  releases.
- Code and configuration are MIT; models and renders are CC BY-NC-SA 4.0. Keep the fan-project
  disclaimer wherever the project is described publicly.
- Branches are `mm/<what-changes>`, and pull requests are squash-merged.
