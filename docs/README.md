# Nice-O-Meter documentation

## Guides, in build order

| Guide | What it covers |
|---|---|
| [printing.md](printing.md) | Files, the 5-plate multicolor print, single-color printing, the test coupon, fit tuning |
| [assembly.md](assembly.md) | Bill of materials, screw lengths, and the 12 assembly steps |
| [wiring.md](wiring.md) | Pin map, servo power, board placement, dial geometry |
| [firmware.md](firmware.md) | Flashing, first boot and Wi-Fi, the web page, PIN, status LED, daily reset, saved state |
| [calibration.md](calibration.md) | Setting the needle's center and end pulses |
| [home-assistant.md](home-assistant.md) | Adding the gauge, entities, the package, the dashboard, automations |
| [web-api.md](web-api.md) | The JSON API for scripts and other software |
| [troubleshooting.md](troubleshooting.md) | Symptoms and fixes |
| [faq.md](faq.md) | Common questions |
| [design.md](design.md) | Design decisions, change history, verification, and gotchas |

## Diagrams

Every diagram has a light and a dark version (`<name>.svg` and `<name>-dark.svg`). The pictures
below follow your GitHub theme.

- **Mermaid sources** are `diagrams/*.mmd`.
- **Hand-drawn SVGs** are `diagrams/src/*.svg`. Their dark colors sit in one
  `@media (prefers-color-scheme: dark)` block.
- `tools/render_diagrams.sh` renders both kinds.

| Diagram | Shows | Used in |
|---|---|---|
| `architecture` | Gauge, browser, Home Assistant, GitHub Pages, and internet time | [README](../README.md#how-it-works) |
| `wiring` | Header pins, servo, and LED plug | [wiring.md](wiring.md) |
| `dial` | Niceness to needle angle, zones, clearance | [wiring.md](wiring.md#dial-geometry-for-firmware-changes), [calibration.md](calibration.md) |
| `first-boot` | Flash, Wi-Fi setup, Home Assistant | [firmware.md](firmware.md#first-boot-and-wi-fi) |
| `setup-window` | The 30-minute setup window | [firmware.md](firmware.md#first-boot-and-wi-fi) |
| `led-states` | What the status LED shows | [firmware.md](firmware.md#status-led) |
| `pin` | Open, PIN set, and locked | [firmware.md](firmware.md#the-pin) |
| `daily-reset` | How the daily reset decides to act | [firmware.md](firmware.md#daily-reset) |
| `data-flow` | Where a change comes from and where it goes | [firmware.md](firmware.md#saved-state) |
| `web-change` | One change from the web page, from request to flash | [web-api.md](web-api.md) |
| `home-assistant` | Entities, package, dashboard, and automations | [home-assistant.md](home-assistant.md) |
| `assembly` | The assembly order | [assembly.md](assembly.md#steps) |
| `print-pipeline` | From `meter.py` to print files and listings | [printing.md](printing.md#rebuilding-from-source) |
| `release` | What a version tag builds and publishes | below |

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="diagrams/release-dark.svg">
  <img src="diagrams/release.svg" alt="Release: a version tag builds the firmware, STL and STEP zips, the GitHub Release, and the Pages site, which serves the flash page and the update manifest" width="460">
</picture>

## Images

| File | What it is | Made by |
|---|---|---|
| `images/render-*.png` | Renders of the assembled meter; `render-cutout.png` has no background (site hero) | `tools/render_previews.py` |
| `images/web-ui-desktop.png`, `-phone`, `-view`, `-settings` | The web page; `-dark` versions too | `tools/capture_media.py` |
| `images/setup-wifi.png`, `setup-joining.png` | The Wi-Fi setup page; `-dark` versions too | `tools/capture_media.py` |
| `images/needle-sweep.gif`, `needle-sweep-dark.gif` | The needle sweeping across the dial | `tools/capture_media.py` |
| `images/social-preview.png` | 1280 x 640 card for link previews and the GitHub social preview | rendered from `render-cutout.png` |
| `images/wiring.png` | The wiring diagram as PNG, for sites that take no SVG | `tools/capture_media.py` |
| `diagrams/video-*.svg` | Placeholders for the demo videos | [publish/media-plan.md](../publish/media-plan.md) |
