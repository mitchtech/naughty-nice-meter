# Agent guide: Nice-O-Meter

The Whoville Naughty-or-Nice Meter: printed parts, ESPHome firmware with a built-in web page, a
Home Assistant package and dashboard, documentation, the GitHub Pages site, and the listings on
Printables, MakerWorld, Thingiverse, Cults3D, Thangs, and Instructables. `CLAUDE.md` is a link
to this file.

## Layout

| Path | Contents |
|---|---|
| `hardware/cad/meter.py` | The whole design, parametric (build123d). Every dimension is in `PARAMS`. |
| `hardware/cad/multicolor.py` | Merges per-color STLs into the 5-plate Bambu project |
| `hardware/tools/print_part.py` | Build tool (copy of the author's print-part skill) |
| `hardware/build.sh` | Rebuilds every print output |
| `hardware/whoville*/` | Build outputs: STL, 3MF, previews, reports, params |
| `firmware/nice-o-meter.yaml` | Public kit: no credentials, captive portal, Improv, API key provisioned by HA, 30-minute provisioning window, no API reboot timeout |
| `firmware/core.yaml` | Shared gauge package (servo, zones, LED, night hours, time zone, PIN) |
| `components/nice_web/` | ESPHome component: web page (`index.html`), Wi-Fi setup page (`setup.html`), JSON API, PIN, logbook |
| `home-assistant/` | Package and stand-alone dashboard |
| `docs/` | Guides, indexed in `docs/README.md` |
| `docs/diagrams/` | `*.mmd` (Mermaid) and `src/*.svg` (hand-drawn, one dark `@media` block) render to `<name>.svg` and `<name>-dark.svg`. `video-*.svg` are video placeholders. |
| `docs/images/` | Renders, web page and setup screenshots (each with a `-dark` twin), needle-sweep GIFs, `wiring.png` |
| `tools/` | `web_ui_mock.py`, `capture_media.py`, `render_previews.py`, `render_diagrams.sh`, `build_site.py`, `check_privacy.sh` |
| `site/` | GitHub Pages showcase (`index.html`, `style.css`, `site.js`). `tools/build_site.py` adds `docs/images`, `docs/diagrams`, the live demo (the real `index.html` plus `site/demo-shim.js`), and the release firmware. `img.themed` with `data-dark` swaps per theme; the theme toggle posts `{nomTheme}` to the demo frame, and the shim switches the page's dark `@media` rules |
| `publish/` | `listing.yaml` (one source for every listing site), `description.md`, `guide.md` (Instructables), `media-plan.md` (photos and videos still to make) |
| `.github/` | CI, release, and Pages workflows; issue forms; PR template; dependabot |

## Commands

| Task | Command |
|---|---|
| Compile the firmware from this checkout | `esphome compile firmware/nice-o-meter.yaml -s nice_web_source ../components` |
| Run the web page without hardware | `python3 tools/web_ui_mock.py` then open http://127.0.0.1:8765/ |
| Regenerate screenshots and the GIFs, light and dark | `uv run tools/capture_media.py` (needs Chrome and ffmpeg) |
| Regenerate model renders | `GRINCHED_FONT=... uv run tools/render_previews.py` |
| Regenerate diagrams, light and dark | `tools/render_diagrams.sh` (needs `mmdc` and perl) |
| Build the Pages site locally | `python3 tools/build_site.py` then `python3 -m http.server -d _site` |
| Rebuild print files | `GRINCHED_FONT=... hardware/build.sh` (needs uv and Bambu Studio) |
| Lint | `yamllint --strict -c .yamllint.yaml .` and `shellcheck hardware/build.sh` |
| Privacy check (also in CI) | `tools/check_privacy.sh`: private IPs, home paths, 32-hex user IDs, tokens, keys |
| Listing bundles | `publish/listing.yaml` is the source for every listing site; the author builds bundles from it with the maker-publish tool into `publish/out/` (gitignored) |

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
- **Logbook sources** are part of the API: 0 Home Assistant or other, 1 Web, 2 start-up, 3 daily
  reset. Add new ones at the end; never renumber.
- **Daily reset** fires once, when the local clock reaches `reset_hour`:00 with the switch on and
  the clock set, and only logs when niceness was not already 0. Off by default.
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
- The site uses Mountains of Christmas (Google Fonts, open license) for display text. Never load
  Grinched on the site: its free license does not cover web fonts or redistribution.
- Code and configuration are MIT; models and renders are CC BY-NC-SA 4.0. Keep the fan-project
  disclaimer wherever the project is described publicly.
- **Media:** every diagram and web-page screenshot ships in light and dark. Docs embed them with
  `<picture><source media="(prefers-color-scheme: dark)" srcset="...-dark..."><img ...></picture>`.
  Regenerate with the tools above; never hand-edit a rendered SVG, edit its `.mmd` or `src/` file.
- When behavior changes, update the matching guide, `docs/web-api.md` for API changes, the mock
  (`tools/web_ui_mock.py`) and demo shim (`site/demo-shim.js`) for new state keys, and CHANGELOG.
- Branches are `mm/<what-changes>`, and pull requests are squash-merged.
