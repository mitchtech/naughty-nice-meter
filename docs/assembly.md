# Assembly

About 30 minutes once the parts are printed. Flash the firmware first (see
[firmware.md](firmware.md)) so you can center the servo before fitting the needle.

## Bill of materials

| Qty | Item | Notes |
|---|---|---|
| 1 | Printed parts | See [printing.md](printing.md) |
| 1 | ESP32 dev board, 38-pin DevKitC layout | Up to 56 x 29 mm, male headers |
| 1 | Turnigy TG9e micro servo | With its stock single-arm horn, horn screw, and 2 tab screws |
| 1 | WS2812 / NeoPixel breakout | One LED, up to 10 mm across, 3-pin plug (+, DIN, -) |
| 2 | M3 x 8 mm button-head screws | Bottom of the back panel. M3 x 6 also works; 10 mm is too long. |
| 2 | M3 x 12 mm button-head screws | Top of the back panel, through the roof tabs. M3 x 10 also works. |
| 4 | M3 heat-set inserts | Standard M3, about 4.6 mm OD x 5-5.7 mm long |
| 3 | Female-to-female dupont jumpers | Servo to header, if the servo plug does not reach |
| 1 | USB cable and 5 V, 1 A supply | Stays plugged in |
| | Double-sided foam tape | Holds the ESP32 on the back panel |
| | CA glue | Snow cap to roof, LED into its socket |
| | Optional: coins or steel shot | Ballast pocket under the stand |

**Screw details.** The back panel is 3 mm thick with a 6.2 mm counterbore 1.4 mm deep, so an
M3 x 8 passes 1.6 mm of panel and reaches 6.4 mm into the 7 mm deep insert hole. A button head
sits nearly flush; a socket-cap head stands about 1.6 mm proud. The insert holes are 4.0 mm
across. The top two screws also pass the roof's 3 mm tabs, so an M3 x 12 reaches 6 mm into the
insert hole (M3 x 10: 4 mm); M3 x 14 is too long. For short, fat inserts (about 5 mm OD x 4 mm long), rebuild with `--set insert_d=4.2`
(this changes the housing).

## Steps

The order matters: the face goes in last, so the needle can be fitted with the servo centered.

<picture><source media="(prefers-color-scheme: dark)" srcset="diagrams/assembly-dark.svg"><img src="diagrams/assembly.svg" alt="Assembly order: back panel, wiring, closing up, finishing" width="620"></picture>

1. Press the 4 heat-set inserts into the corner bosses inside the back of the housing.
2. Screw the servo to the two U-shaped fins on the back panel: shaft facing forward (toward the
   dial), body hanging down, screws driven in from the front.
3. Stick the ESP32 into its guide rails on the back panel (above the upper servo fin), component
   side toward the panel, header pins pointing forward.
4. Plug the USB cable into the board. Press the cable up into the round hole low on the panel,
   just right of the servo (seen from the front), through the slot in the panel's bottom edge.
   The housing floor closes the slot once the panel is in.
5. Wire the servo to the header: signal to GPIO13, + to 3V3, - to GND
   (see [wiring.md](wiring.md)).
6. Status LED: glue the WS2812 breakout into the square socket behind the white lens (front, top
   left seen from the front), LED facing forward. Run its 3 wires up and back over the top of the
   face slot, in the groove under the roof, and plug them onto GPIO25 (+), GPIO26 (DIN), and
   GPIO27 (-).
7. Slide the panel into the back of the housing. The servo gear boss pokes through where the face
   will go. Fasten the bottom two corners with the M3 x 8 screws. The top two screws go in with
   the roof.
8. Drop the dial face into its slot from the top. The notch at its bottom straddles the gear boss.
9. Center the servo: power the gauge and turn on **Assembly hold** (web page Settings >
   Calibration, or the Home Assistant switch). Fit the horn pointing straight up, screw it down,
   then press the needle over the horn. Turn Assembly hold off.
10. Fit the roof, with its two tabs hanging down over the top corners of the back panel and the
    plugs on the tabs seated in the panel's screw counterbores. The LED wires sit in the groove
    under it. Fasten the tabs with the M3 x 12 screws.
11. Drop the snow cap over the roof peg and glue it along the roof line with a few dots of CA
    glue. Plug the spire onto the peg.
12. Set the meter in the stand. It leans back 15 degrees. With the optional flat stand
    (`hardware/whoville-stand-flat/`), it stands upright instead.

Then calibrate the needle ends: see [calibration.md](calibration.md).

**Swapping the face:** unscrew the two top screws, lift the roof, pull the face straight up, drop the new one in. The needle
stays on.
