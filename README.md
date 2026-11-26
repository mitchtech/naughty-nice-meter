# Whoville Naughty-or-Nice Meter

**The Nice-O-Meter:** a Grinch-inspired, 3D-printed "naughty or nice" gauge. A servo swings a
heart-tipped needle across a five-zone dial, from **COAL** to **SUPER NICE**, inside a lopsided
storybook house with a candy-stripe bezel, a snowy crooked roof, and a bent spire. An ESP32 runs
it with its own web page, and Home Assistant can drive it too.

<p align="center">
  <img src="docs/images/render-three-quarter.png" alt="Rendered Nice-O-Meter: a green storybook house with a red snowy roof, candy-stripe bezel, and a needle pointing at Super Nice" width="420">
  <img src="docs/images/needle-sweep.gif" alt="The gauge's web page with the needle sweeping from Super Nice to Coal and back" width="380">
</p>

> Unofficial fan project, not affiliated with or endorsed by Dr. Seuss Enterprises.

**[Project site and browser installer](https://mitchtech.github.io/naughty-nice-meter/)** ·
[Printables](#get-the-files) · [MakerWorld](#get-the-files) · [Thingiverse](#get-the-files)

## Features

- **Prints in 5 plates** on a 4-color AMS printer (about 8 hours and 285 g of PETG), or as
  single-color STLs for any printer.
- **No soldering.** The servo and the status LED plug straight onto the ESP32's header pins.
- **Its own web page** at `http://nice-o-meter.local/`: the gauge, Naughtier/Nicer buttons, a
  slider, zone buttons, a 7-day chart, a logbook, and a read-only `/view` for a TV.
- **A PIN for changes**, so anyone can look but only you can move the needle.
- **Status LED** in the zone's color, dark during night hours you choose.
- **Home Assistant** discovers it, and a package and dashboard add charts, nudge counts, and
  automations.
- **Install from the browser** and receive firmware updates in Home Assistant.

## Quick start

| I want to... | Go to |
|---|---|
| Print the parts | [docs/printing.md](docs/printing.md) |
| See what to buy and assemble it | [docs/assembly.md](docs/assembly.md) |
| Wire it | [docs/wiring.md](docs/wiring.md) |
| Flash the firmware | [docs/firmware.md](docs/firmware.md), or the [browser installer](https://mitchtech.github.io/naughty-nice-meter/) |
| Calibrate the needle | [docs/calibration.md](docs/calibration.md) |
| Add it to Home Assistant | [docs/home-assistant.md](docs/home-assistant.md) |
| Script it | [docs/web-api.md](docs/web-api.md) |
| Fix something | [docs/troubleshooting.md](docs/troubleshooting.md), [docs/faq.md](docs/faq.md) |
| Change the design | [docs/design.md](docs/design.md) |

## Bill of materials

| Qty | Part |
|---|---|
| 1 | ESP32 dev board, 38-pin DevKitC layout (classic ESP32, male headers) |
| 1 | Turnigy TG9e micro servo (SG90 class) with its horn and screws |
| 1 | WS2812 / NeoPixel single-LED breakout with a 3-pin plug |
| 4 | M3 x 8 mm button-head screws and 4 M3 heat-set inserts |
| 1 | USB cable and 5 V, 1 A supply |
| ~285 g | PETG: white, black, red, and green |

## How it works

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/diagrams/architecture-dark.svg">
  <img src="docs/diagrams/architecture.svg" alt="Architecture: the browser and Home Assistant both control the gauge on the home network; GitHub Pages provides the flash page and update manifest; internet time sets the clock">
</picture>

The gauge holds all the state: niceness, calibration, settings, PIN, and a logbook of the last
200 changes. The web page and Home Assistant are two views of the same gauge, so a change from
either shows up on both.

| Wiring | Status LED |
|---|---|
| <img src="docs/diagrams/wiring.svg" alt="Wiring: servo signal to GPIO13, + to 3V3, - to GND; LED + to GPIO25, data to GPIO26, - to GPIO27" width="420"> | <picture><source media="(prefers-color-scheme: dark)" srcset="docs/diagrams/led-states-dark.svg"><img src="docs/diagrams/led-states.svg" alt="LED states: blue pulse while Wi-Fi is down, zone color when connected, off at night" width="300"></picture> |

## The web page

| Desktop | Phone | Display view |
|---|---|---|
| <img src="docs/images/web-ui-desktop.png" alt="Web page on a desktop: gauge, adjust controls, 7-day chart, logbook, settings" width="320"> | <img src="docs/images/web-ui-phone.png" alt="Web page on a phone" width="160"> | <img src="docs/images/web-ui-view.png" alt="Read-only display view with a large gauge" width="320"> |

## Get the files

- **Multicolor (AMS):** [`hardware/whoville-small-multicolor/p2s.3mf`](hardware/whoville-small-multicolor/p2s.3mf)
- **Single-color STLs:** [`hardware/whoville-small/stl/`](hardware/whoville-small/stl/) and
  [`hardware/whoville-small-face/stl/`](hardware/whoville-small-face/stl/)
- **STEP files:** in each [release](https://github.com/mitchtech/naughty-nice-meter/releases)
- **Printables, MakerWorld, and Thingiverse:** links will be listed here once the models are published.

## Repository

| Path | Contents |
|---|---|
| [`hardware/`](hardware/) | Parametric source (`cad/meter.py`), the build script, and every print file |
| [`firmware/`](firmware/) | ESPHome configs: the public kit and the shared `core.yaml` |
| [`components/nice_web/`](components/nice_web/) | The ESPHome component that serves the web page and API |
| [`home-assistant/`](home-assistant/) | Package and dashboard |
| [`docs/`](docs/) | Guides, diagrams, and images |
| [`tools/`](tools/) | Mock gauge server, render and screenshot scripts, diagram renderer |

## Credits and license

- Firmware, web page, Home Assistant configuration, and scripts: [MIT](LICENSE).
- 3D models, renders, and print files: [CC BY-NC-SA 4.0](LICENSE-MODELS). Share and remix with
  credit, no commercial use, and share remixes alike.
- Dial lettering uses the **Grinched** font by [Sharkshock](https://www.sharkshock.net), free for
  personal use. It is not included.
- Built with [ESPHome](https://esphome.io), [build123d](https://github.com/gumyr/build123d), and
  [ESP Web Tools](https://esphome.github.io/esp-web-tools/).
