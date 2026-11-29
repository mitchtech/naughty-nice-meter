# Contributing

Thanks for helping. Builds, fixes, translations of the docs into clearer English, and photos of
your gauge are all welcome.

## Show your build

Post photos in [Discussions](https://github.com/mitchtech/naughty-nice-meter/discussions) under
**Show and tell**. Mention your printer, filament, and anything you changed.

## Report a problem

Use the [issue forms](https://github.com/mitchtech/naughty-nice-meter/issues/new/choose): one for
print and fit problems, one for build and firmware problems. Check
[troubleshooting.md](docs/troubleshooting.md) first. Never paste your Wi-Fi password, API key,
or web PIN into an issue.

## Change the code or docs

1. Fork, then branch from `main` with a name that says what changes, such as
   `fix-led-night-hours`.
2. Keep each pull request to one change. Describe what changes and how you checked it.
3. Run the checks that apply:

   | Changed | Check |
   |---|---|
   | Anything | `tools/check_privacy.sh` (no IP addresses, home paths, or keys) |
   | YAML | `yamllint --strict -c .yamllint.yaml .` |
   | Shell scripts | `shellcheck hardware/build.sh tools/*.sh` |
   | Python tools | `ruff check tools` |
   | Firmware or `nice_web` | `esphome compile firmware/nice-o-meter.yaml -s nice_web_source ../components` |
   | The web page | `python3 tools/web_ui_mock.py`, then open http://127.0.0.1:8765/ in light and dark mode |
   | Diagrams | `tools/render_diagrams.sh`, and commit the `.svg` and `-dark.svg` it writes |
   | Screenshots | `uv run tools/capture_media.py` (both color schemes) |
   | Print files | `hardware/build.sh`; never edit an STL or 3MF by hand |

4. CI compiles the firmware and runs the linters and the privacy check on every pull request.
   Pull requests are squash-merged.

[AGENTS.md](AGENTS.md) lists the invariants (dial geometry, pins, the Home Assistant entity
names) that changes must keep.

## Licenses

By contributing you agree that code and configuration are released under [MIT](LICENSE), and
models, renders, and print files under [CC BY-NC-SA 4.0](LICENSE-MODELS).

Everyone taking part follows the [code of conduct](CODE_OF_CONDUCT.md).
