# Printing the Nice-O-Meter

The printed parts of the Whoville Naughty-or-Nice Meter: a lopsided storybook house with a
candy-stripe bezel, a snowy crooked roof, a bent spire, a heart-tipped needle, and a snowdrift
stand. Overall about **143 W x 190 H mm** with roof and spire, **47 mm** deep, with a 48 mm needle.

There are two ways to print it:

- **Multicolor (AMS):** one Bambu Studio project, 5 plates, colors already assigned. Built for a
  Bambu P2S with AMS and works on any 4-color Bambu printer.
- **Single-color:** one STL per piece, plus per-color STLs for the bezel stripes and dial
  lettering. Print in any color on any printer and paint, or swap filament by hand.

## Files

| Path | What it is |
|---|---|
| `hardware/whoville-multicolor/p2s.3mf` | **The multicolor project.** 5 plates, colors assigned |
| `hardware/whoville/stl/*.stl` | Body pieces: `housing`, `back_panel`, `roof`, `roof_snow`, `needle`, `spire`, `stand`, and the housing color inlays `housing_red`, `housing_white` |
| `hardware/whoville-stand-flat/` | **Optional flat stand.** The house stands upright in a low tray with the same snowbank across the front (16 mm tall, 44 min, 27 g, white) instead of leaning back in the tilted stand. Print it in place of `stand` |
| `hardware/whoville-face/stl/*.stl` | Dial face: `face` (the whole plate in one color) and its inlays `face_black`, `face_red`, `face_green` |
| `hardware/whoville/p2s.3mf`, `hardware/whoville-face/p2s.3mf` | Single-color Bambu projects, every piece on one plate |
| `hardware/*/part.3mf` | Generic 3MF of the same pieces for other slicers |
| `hardware/whoville/coupon/` | **Print this first.** A small test-fit piece |
| `hardware/*/preview.png` | Views and cross sections of every piece. Red = overhang or ceiling, orange = wall under 0.8 mm |
| `hardware/*/report.json` | Sizes, weights, warnings, dimension checks, and slice stats per piece |
| `hardware/*/params.json`, `source.py` | The exact values and script used for each build |
| STEP files | In each [release](https://github.com/mitchtech/naughty-nice-meter/releases) as `step.zip`, for Fusion, Onshape, or FreeCAD |

No pre-sliced G-code is included: slice the project yourself (see [Bambu gotchas](design.md#bambu-gotchas)).

## Multicolor print

Printer settings: textured PEI plate, Bambu PETG Basic, 0.2 mm layers, 3 walls, 15% infill, no
supports. AMS slots:

| Slot | Color |
|---|---|
| 1 | white |
| 2 | black |
| 3 | red |
| 4 | green |

Open `hardware/whoville-multicolor/p2s.3mf` in Bambu Studio, click **Slice all**, then print
each plate.

| Plate | Pieces | Colors | Time | Weight |
|---|---|---|---|---|
| 1 | housing | green, red and white candy stripes, white LED lens | 2h13m | 80.4 g |
| 2 | dial face | white, black, red, green | 0h57m | 27.0 g |
| 3 | roof, needle | red | 1h21m | 54.6 g |
| 4 | back panel | green | 1h04m | 29.4 g |
| 5 | stand, snow cap, spire | white | 2h40m | 95.3 g |
| | **total** | | **~8h15m** | **~287 g** |

The housing and the dial face print face-down. All their color changes happen in the first 3
layers (5 at the LED lens), so purge waste stays small. Every other plate is one color.

## Single-color print

Print each STL in `hardware/whoville/stl/` and `hardware/whoville-face/stl/face.stl`
in any filament, with the same settings. The inlay STLs (`housing_red`, `housing_white`,
`face_black`, `face_red`, `face_green`) are only needed for a multicolor print: they are the
stripes and letters, and they share coordinates with their base piece. With a single-color
printer you can:

- print the plain pieces and paint the stripes, zones, and lettering, or
- load the base piece and its inlays together in your slicer as one multi-part object and assign
  colors there, if your printer has any multi-material option.

The inlays sit side by side with the base color in the same first layers, so a single manual
filament swap does not reproduce them.

## Before the full print

1. Print the coupon: `hardware/whoville/coupon/p2s.3mf`, about 37 minutes and 9 g. It holds a
   slice of the servo mount, the needle hub, and the face notch corner.
2. Check that the servo tab holes line up with the pilot holes, the needle presses onto the horn,
   and the face notch clears the servo gear boss.
3. Caliper your ESP32 board and check it against `board_l` 56 mm and `board_w` 29 mm.
4. If anything is off, change the value and rebuild (below).

Every servo and horn dimension comes from published SG90-class numbers, not a measured TG9e. The
needle hub has already been loosened once after a real print.

## Fit tuning

| Problem | Change |
|---|---|
| Needle tight on the round hub of the horn | Raise `clear_hub` (default 0.1 mm per side, extra on the hub only) |
| Needle tight on the horn arm | Raise `clear_press` (default 0.12 mm per side) |
| Needle loose or spins on the horn | Lower `clear_press` (the arm is what holds it) |
| Face sticks in its slot | Raise `clear_slide` (default 0.3 mm per side) |
| Back panel or roof tongue too tight or loose | Change `clear_snug` (default 0.2 mm per side) |
| Servo tabs don't match the pilot holes | Caliper and set `servo_hole_pitch`, `servo_l`, `servo_w`, and the other `servo_*` values |
| Horn doesn't match the needle pocket | Caliper and set `horn_hub_d`, `horn_arm_len`, `horn_arm_w0`, `horn_arm_w1`, `horn_arm_t` |
| ESP32 doesn't fit the rails | Set `board_l`, `board_w`, and `board_standoff` (module height plus tape) |
| Different heat-set inserts | Set `insert_d` (and `insert_depth`) |

Only reprint the pieces a change touches. `clear_hub` and `clear_press` only change the needle,
and `board_*` only changes the back panel.

## Rebuilding from source

<picture><source media="(prefers-color-scheme: dark)" srcset="diagrams/print-pipeline-dark.svg"><img src="diagrams/print-pipeline.svg" alt="Print pipeline: meter.py and build.sh make the body, face, and coupon builds; multicolor.py merges them into the 5-plate project; releases carry STL and STEP zips" width="480"></picture>

Everything comes from one parametric [build123d](https://github.com/gumyr/build123d) script,
`hardware/cad/meter.py`. To rebuild:

1. Install [uv](https://docs.astral.sh/uv/) and Bambu Studio.
2. Download the "Grinched" font by [Sharkshock](https://www.sharkshock.net) (free for personal
   use). It is used for all dial lettering and is not included in this repository.
3. Run the build, pointing at the font if it is not in `~/Library/Fonts`:

   ```sh
   GRINCHED_FONT=/path/to/GrinchedRegular.otf hardware/build.sh
   ```

To change a dimension from the fit-tuning table, add `--set name=value` to the first two commands
in `hardware/build.sh`, then rerun it so the multicolor project picks up the change. The
`--slice` step only verifies: it prints time, grams, and colors per plate and then deletes the
sliced file.

Each build checks its key dimensions and exits with an error if a piece is not watertight, does
not fit the bed, or fails a check. `hardware/tools/print_part.py` is the build tool; it is a copy
of the author's `print-part` tool so this repository builds on its own.
