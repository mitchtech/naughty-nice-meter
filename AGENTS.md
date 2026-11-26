# Agent guide: Nice-O-Meter

The repository for the Whoville Naughty-or-Nice Meter: printed parts, ESPHome firmware with a
built-in web interface, a Home Assistant package and dashboard, documentation, and the public
site. Details are added as each part lands.

## Layout

| Path | Contents |
|---|---|
| `hardware/` | Parametric CAD source and the small Whoville print files |
| `firmware/` | ESPHome public kit, shared gauge package, `nice_web` component |
| `home-assistant/` | Package and stand-alone dashboard |
| `docs/` | Build, wiring, firmware, Home Assistant, and design documentation |
| `site/` | GitHub Pages site and browser flash page |
| `publish/` | Listing source for Printables, MakerWorld, and Thingiverse |

## Rules

- Never commit secrets, local IP addresses, Home Assistant user IDs, or personal details.
- Code and configuration are MIT; models and renders are CC BY-NC-SA 4.0.
