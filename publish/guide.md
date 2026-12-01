A Whoville- and Grinch-inspired naughty-or-nice gauge for the holidays. A micro servo swings a
heart-tipped needle across a five-zone dial, from COAL to SUPER NICE, inside a lopsided storybook
house with a candy-stripe bezel, a snowy crooked roof, and a bent spire. An ESP32 inside serves
its own web page (no app, no cloud), and Home Assistant discovers it automatically.

It prints in 5 plates on a 4-color AMS printer (about 8 hours and 285 g of PETG) or as
single-color STLs, and it needs no soldering. Every step below links to the full guide in the
repository.

![The finished meter](../docs/images/render-three-quarter.png)
![The needle sweeping across the dial](../docs/images/needle-sweep.gif)

## Supplies

- Printed parts (next step)
- ESP32 dev board, 38-pin DevKitC layout, male headers, up to 56 x 29 mm
- Turnigy TG9e (SG90-class) micro servo, with its single-arm horn, horn screw, and 2 tab screws
- WS2812 / NeoPixel single-LED breakout with a 3-pin plug (+, DIN, -), up to 10 mm across
- 2 M3 x 8 mm and 2 M3 x 12 mm button-head screws, and 4 M3 heat-set inserts
- 3 female-to-female dupont jumpers, if the servo plug does not reach the header
- USB data cable and a 5 V, 1 A supply
- Double-sided foam tape and CA glue
- Optional: coins or steel shot for the ballast pocket under the stand

Full bill of materials and screw details: [docs/assembly.md](https://github.com/mitchtech/naughty-nice-meter/blob/main/docs/assembly.md)

## Print the Test Coupon

Print `hardware/whoville/coupon/p2s.3mf` first (about 37 minutes, 9 g). It holds a slice of
the servo mount, the needle hub, and the face notch.

- Check that the servo tab holes line up with the pilot holes.
- Check that the needle presses onto the servo horn.
- Check that the face notch clears the servo gear boss.

If anything is off, the parametric source in the repository rebuilds the parts with a corrected
value: [docs/printing.md](https://github.com/mitchtech/naughty-nice-meter/blob/main/docs/printing.md)

![Print preview](../hardware/whoville/preview.png)

## Print the Parts

Open `hardware/whoville-multicolor/p2s.3mf` in Bambu Studio, click Slice all, and print each
plate. Settings: textured PEI plate, PETG, 0.2 mm layers, 3 walls, 15% infill, no supports. AMS
slots: 1 white, 2 black, 3 red, 4 green.

1. Housing: green with red and white candy stripes and a white LED lens (2h13m)
2. Dial face: white, black, red, and green (57m)
3. Roof and needle: red (1h21m)
4. Back panel: green (1h04m)
5. Stand, snow cap, and spire: white (2h40m)

The housing and dial face print face-down, and all their color changes are in the first few
layers. No AMS? Print the single-color STLs and paint or glue the color inlays.

![Dial face preview](../hardware/whoville-face/preview.png)

## Flash the Firmware

Flash the ESP32 before assembly, so you can center the servo before fitting the needle.

1. Plug the ESP32 into a computer with a USB data cable.
2. Open [mitchtech.github.io/naughty-nice-meter](https://mitchtech.github.io/naughty-nice-meter/)
   in Chrome or Edge and click Install.
3. When it finishes, choose your Wi-Fi network and enter its password in the same dialog.

Missed the Wi-Fi step? The gauge opens a "Nice-O-Meter Setup" network for 30 minutes after power
on. Join it from a phone and pick your network.

Details: [docs/firmware.md](https://github.com/mitchtech/naughty-nice-meter/blob/main/docs/firmware.md)

![Choosing a network on the setup page](../docs/images/setup-wifi.png)

## Wire It

No soldering: everything plugs onto the header pins.

- Servo signal to GPIO13, + to 3V3, - to GND
- LED + to GPIO25, DIN to GPIO26, - to GPIO27

GPIO25, 26, and 27 sit side by side, so the LED's 3-pin plug fits straight on. The + wire must go
on GPIO25: the plug fits either way round, and reversed it drives the LED backward.

Details, including 5 V servo power: [docs/wiring.md](https://github.com/mitchtech/naughty-nice-meter/blob/main/docs/wiring.md)

![Wiring diagram](../docs/images/wiring.png)

## Assemble the Back Panel

1. Press the 4 heat-set inserts into the corner bosses inside the back of the housing.
2. Screw the servo to the two U-shaped fins on the back panel: shaft facing forward, body hanging
   down, screws driven in from the front.
3. Stick the ESP32 into its guide rails above the upper servo fin, component side toward the
   panel, header pins pointing forward.
4. Plug the USB cable into the board, then press the cable up into the round hole low on the
   panel, just right of the servo, through the slot in the panel's bottom edge.
5. Wire the servo and the LED to the header (previous step). Glue the LED breakout into the square
   socket behind the white lens, LED facing forward, and run its wires over the top of the face
   slot.

## Close the Case

1. Slide the panel into the back of the housing. The servo gear boss pokes through where the face
   will go. Fasten the bottom two corners with the M3 x 8 screws. The top two go in with the
   roof.
2. Drop the dial face into its slot from the top. The notch at its bottom straddles the gear boss.

## Fit the Needle

1. Power the gauge and turn on Assembly hold (web page Settings > Calibration, or the Home
   Assistant switch). The servo parks at its center.
2. Fit the horn pointing straight up and screw it down.
3. Press the needle over the horn, then turn Assembly hold off.

## Roof, Spire, and Stand

1. Fit the roof, with its two tabs hanging down over the top corners of the back panel and the
   plugs on the tabs seated in the panel's screw counterbores. The LED wires sit in the groove
   under it. Fasten the tabs with the M3 x 12 screws.
2. Drop the snow cap over the roof peg and glue it along the roof line with a few dots of CA
   glue. Plug the spire onto the peg.
3. Set the meter in the stand. It leans back 15 degrees. Add coins or steel shot to the ballast
   pocket if it tips.

Full assembly guide: [docs/assembly.md](https://github.com/mitchtech/naughty-nice-meter/blob/main/docs/assembly.md)

![Front view](../docs/images/render-front.png)

## Calibrate the Needle

Servos vary, so set the needle ends on the assembled gauge (web page Settings > Calibration).

1. Adjust Pulse at center until the needle points straight up.
2. Adjust Pulse at Coal end in small steps (5-20 us) until the needle sits on the COAL end.
3. Do the same with Pulse at Super Nice end.
4. Set Niceness to 0, +10, and -10 to check.

Approach the ends slowly: there are no end stops, and driving past them can pop the needle off.

Details: [docs/calibration.md](https://github.com/mitchtech/naughty-nice-meter/blob/main/docs/calibration.md)

## Use It

Open `http://nice-o-meter.local/`: the gauge, Naughtier and Nicer buttons, a slider, zone
buttons, a 7-day chart, and a logbook. A PIN keeps the controls yours, and `/view` is a read-only
display for a TV. The status LED shows the zone color and goes dark during night hours you choose.

Home Assistant discovers the gauge automatically. The repository also has a package and a
dashboard with charts, nudge counts, and automations:
[docs/home-assistant.md](https://github.com/mitchtech/naughty-nice-meter/blob/main/docs/home-assistant.md)

![The web page](../docs/images/web-ui-desktop.png)
![The web page on a phone](../docs/images/web-ui-phone.png)

Unofficial fan project, not affiliated with or endorsed by Dr. Seuss Enterprises. Licensed CC
BY-NC-SA 4.0.
