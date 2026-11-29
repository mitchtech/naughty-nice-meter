# Whoville Naughty-or-Nice Meter

**The Nice-O-Meter:** a Grinch-inspired, 3D-printed "naughty or nice" gauge. A servo swings a
heart-tipped needle across a five-zone dial, from **COAL** to **SUPER NICE**, inside a lopsided
storybook house with a candy-stripe bezel, a snowy crooked roof, and a bent spire. An ESP32 runs
it with its own web page, and Home Assistant can drive it too.

[![CI](https://github.com/mitchtech/naughty-nice-meter/actions/workflows/ci.yml/badge.svg)](https://github.com/mitchtech/naughty-nice-meter/actions/workflows/ci.yml)
[![ESPHome](https://img.shields.io/badge/ESPHome-2026.10.2-000?logo=esphome)](https://esphome.io)
[![Home Assistant](https://img.shields.io/badge/Home%20Assistant-ready-41BDF5?logo=homeassistant&logoColor=white)](docs/home-assistant.md)
[![Code: MIT](https://img.shields.io/badge/code-MIT-2e7d32)](LICENSE)
[![Models: CC BY-NC-SA 4.0](https://img.shields.io/badge/models-CC%20BY--NC--SA%204.0-c62828)](LICENSE-MODELS)

<p align="center">
  <img src="docs/images/render-three-quarter.png" alt="Rendered Nice-O-Meter: a green storybook house with a red snowy roof, candy-stripe bezel, and a needle pointing at Super Nice" width="420">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/needle-sweep-dark.gif">
    <img src="docs/images/needle-sweep.gif" alt="The gauge's web page with the needle sweeping from Super Nice to Coal and back" width="380">
  </picture>
</p>

> Unofficial fan project, not affiliated with or endorsed by Dr. Seuss Enterprises.

**[Project site, live demo, and browser installer](https://mitchtech.github.io/naughty-nice-meter/)** ·
[Docs](docs/README.md) · [Get the files](#get-the-files) · [Discussions](https://github.com/mitchtech/naughty-nice-meter/discussions)

## See it move

<!-- VIDEO: demo of the real gauge. Replace this picture with the video: drag the .mp4 into a
GitHub editor to get a user-attachments URL and paste that URL on its own line, or link a
YouTube video with a thumbnail. Also set videos.demo in publish/listing.yaml. -->
<a href="https://mitchtech.github.io/naughty-nice-meter/#video">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/diagrams/video-demo-dark.svg">
    <img src="docs/diagrams/video-demo.svg" alt="Demo video of the real Nice-O-Meter, coming soon" width="640">
  </picture>
</a>

Until the video is up, [try the live demo](https://mitchtech.github.io/naughty-nice-meter/demo/):
it is the gauge's real web page running in your browser against a simulated gauge.

## Features

- **Prints in 5 plates** on a 4-color AMS printer (about 8 hours and 287 g of PETG), or as
  single-color STLs for any printer.
- **No soldering.** The servo and the status LED plug straight onto the ESP32's header pins.
- **Its own web page** at `http://nice-o-meter.local/`: the gauge, Naughtier/Nicer buttons, a
  slider, zone buttons, a 7-day chart, a logbook, and a read-only `/view` for a TV. Light and
  dark mode follow the device.
- **A PIN for changes**, so anyone can look but only you can move the needle.
- **Daily reset** (optional): back to OK at an hour you choose, for a fresh start every morning.
- **Status LED** in the zone's color, dark during night hours you choose.
- **Home Assistant** discovers it, and a package and dashboard add charts, nudge counts, and
  automations.
- **Install from the browser** and receive firmware updates in Home Assistant.
- **No cloud, no app, no account.** The gauge only reaches the internet for the time of day and
  update checks.

## Quick start

| I want to... | Go to |
|---|---|
| Print the parts | [docs/printing.md](docs/printing.md) |
| See what to buy and assemble it | [docs/assembly.md](docs/assembly.md) |
| Wire it | [docs/wiring.md](docs/wiring.md) |
| Flash the firmware | [docs/firmware.md](docs/firmware.md), or the [browser installer](https://mitchtech.github.io/naughty-nice-meter/#install) |
| Calibrate the needle | [docs/calibration.md](docs/calibration.md) |
| Add it to Home Assistant | [docs/home-assistant.md](docs/home-assistant.md) |
| Script it | [docs/web-api.md](docs/web-api.md) |
| Fix something | [docs/troubleshooting.md](docs/troubleshooting.md), [docs/faq.md](docs/faq.md) |
| Change the design | [docs/design.md](docs/design.md) |
| Every guide and diagram | [docs/README.md](docs/README.md) |

## Bill of materials

| Qty | Part |
|---|---|
| 1 | ESP32 dev board, 38-pin DevKitC layout (classic ESP32, male headers) |
| 1 | Turnigy TG9e micro servo (SG90 class) with its horn and screws |
| 1 | WS2812 / NeoPixel single-LED breakout with a 3-pin plug |
| 4 | M3 button-head screws (2 x 8 mm, 2 x 12 mm) and 4 M3 heat-set inserts |
| 1 | USB cable and 5 V, 1 A supply |
| ~287 g | PETG: white, black, red, and green |

Details, alternatives, and screw lengths: [docs/assembly.md](docs/assembly.md#bill-of-materials).

## How it works

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/diagrams/architecture-dark.svg">
  <img src="docs/diagrams/architecture.svg" alt="Architecture: the browser and Home Assistant both control the gauge on the home network; GitHub Pages provides the flash page and update manifest; internet time sets the clock">
</picture>

The gauge holds all the state: niceness, calibration, settings, PIN, and a logbook of the last
200 changes. The web page and Home Assistant are two views of the same gauge, so a change from
either shows up on both.

| Wiring | Dial |
|---|---|
| <picture><source media="(prefers-color-scheme: dark)" srcset="docs/diagrams/wiring-dark.svg"><img src="docs/diagrams/wiring.svg" alt="Wiring: servo signal to GPIO13, + to 3V3, - to GND; LED + to GPIO25, data to GPIO26, - to GPIO27" width="420"></picture> | <picture><source media="(prefers-color-scheme: dark)" srcset="docs/diagrams/dial-dark.svg"><img src="docs/diagrams/dial.svg" alt="Dial: niceness -10 to +10 maps to -80 to +80 degrees, 8 degrees per step, across five zones" width="420"></picture> |

More diagrams, all in light and dark: [first boot](docs/firmware.md#first-boot-and-wi-fi),
[setup window](docs/firmware.md#first-boot-and-wi-fi), [status LED](docs/firmware.md#status-led),
[PIN](docs/firmware.md#the-pin), [daily reset](docs/firmware.md#daily-reset),
[where changes come from](docs/firmware.md#saved-state), [a change from the web page](docs/web-api.md),
[Home Assistant](docs/home-assistant.md), [assembly order](docs/assembly.md#steps),
[print files](docs/printing.md#rebuilding-from-source), and [releases](docs/README.md#diagrams).

## The web page

| Desktop | Phone | Display view |
|---|---|---|
| <picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/web-ui-desktop-dark.png"><img src="docs/images/web-ui-desktop.png" alt="Web page on a desktop: gauge, adjust controls, 7-day chart, logbook, settings" width="320"></picture> | <picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/web-ui-phone-dark.png"><img src="docs/images/web-ui-phone.png" alt="Web page on a phone" width="160"></picture> | <picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/web-ui-view-dark.png"><img src="docs/images/web-ui-view.png" alt="Read-only display view with a large gauge" width="320"></picture> |

Screenshots follow your GitHub theme. Both versions are in [docs/images/](docs/images/):
`*-dark.png` is dark mode.

## Home Assistant

<!-- VIDEO: Home Assistant demo. Replace this picture with the video, as above. Also set
videos.home_assistant in publish/listing.yaml. -->
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/diagrams/video-home-assistant-dark.svg">
  <img src="docs/diagrams/video-home-assistant.svg" alt="Home Assistant demo video, coming soon" width="480">
</picture>

Home Assistant discovers the gauge, every setting becomes an entity, and the
[package and dashboard](home-assistant/) add a nudge script for automations and voice, season
nudge counts, time-in-zone sensors, and charts. See [docs/home-assistant.md](docs/home-assistant.md).

## Get the files

- **Multicolor (AMS):** [`hardware/whoville-multicolor/p2s.3mf`](hardware/whoville-multicolor/p2s.3mf)
- **Single-color STLs:** [`hardware/whoville/stl/`](hardware/whoville/stl/) and
  [`hardware/whoville-face/stl/`](hardware/whoville-face/stl/)
- **Test-fit coupon:** [`hardware/whoville/coupon/`](hardware/whoville/coupon/)
- **STEP files:** in each [release](https://github.com/mitchtech/naughty-nice-meter/releases)
- **Printables, MakerWorld, Thingiverse, Cults3D, Thangs, and Instructables:** links will be
  listed here once the models are published.

## Repository

| Path | Contents |
|---|---|
| [`hardware/`](hardware/) | Parametric source (`cad/meter.py`), the build script, and every print file |
| [`firmware/`](firmware/) | ESPHome configs: the public kit and the shared `core.yaml` |
| [`components/nice_web/`](components/nice_web/) | The ESPHome component that serves the web page, setup page, and API |
| [`home-assistant/`](home-assistant/) | Package and dashboard |
| [`docs/`](docs/) | Guides, diagrams (light and dark), and images |
| [`site/`](site/) | The GitHub Pages showcase, live demo, and installer |
| [`publish/`](publish/) | Listing text and settings for the model sites, and the media plan |
| [`tools/`](tools/) | Mock gauge server, render and screenshot scripts, diagram renderer, privacy check |

## Contributing

Made one? Show it off in [Discussions](https://github.com/mitchtech/naughty-nice-meter/discussions).
Stuck on a build or print? Open an [issue](https://github.com/mitchtech/naughty-nice-meter/issues/new/choose).
Code and doc changes are welcome: see [CONTRIBUTING.md](CONTRIBUTING.md). Security reports go
through [SECURITY.md](SECURITY.md).

## Credits and license

- Firmware, web page, Home Assistant configuration, and scripts: [MIT](LICENSE).
- 3D models, renders, and print files: [CC BY-NC-SA 4.0](LICENSE-MODELS). Share and remix with
  credit, no commercial use, and share remixes alike.
- Dial lettering uses the **Grinched** font by [Sharkshock](https://www.sharkshock.net), free for
  personal use. It is not included.
- Built with [ESPHome](https://esphome.io), [build123d](https://github.com/gumyr/build123d), and
  [ESP Web Tools](https://esphome.github.io/esp-web-tools/).
