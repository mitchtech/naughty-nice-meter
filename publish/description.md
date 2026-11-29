A Whoville- and Grinch-inspired **naughty-or-nice gauge** for the holidays. A micro servo swings a heart-tipped needle across a five-zone dial (**COAL, NAUGHTY, OK, NICE, SUPER NICE**) inside a lopsided storybook house with a candy-stripe bezel, a snowy crooked roof, and a bent spire. It sits in a snowdrift stand.

An ESP32 inside runs it. The gauge serves its **own web page** (no app, no cloud): Naughtier and Nicer buttons, a slider, a 7-day chart, a logbook, and a read-only display view. A PIN keeps the controls yours. It also works with **Home Assistant**, which discovers it automatically.

## Print

- **Multicolor:** one Bambu Studio project, 5 plates, colors assigned for a 4-color AMS (white, black, red, green). About 8 hours and 285 g of PETG.
- **Single-color:** an STL per piece, plus the color inlays as separate STLs, for any printer.
- Print the small **test coupon** first (about 37 minutes) to check the servo, needle, and face fits.
- Settings: PETG, 0.2 mm layers, 3 walls, 15% infill, no supports, textured plate. The housing and face print face-down; all color changes are in the first few layers.

## Build

- ESP32 dev board, 38-pin DevKitC layout
- Turnigy TG9e (SG90-class) micro servo
- WS2812 single-LED breakout with a 3-pin plug
- 4 M3 screws (2 x 8 mm, 2 x 12 mm) and 4 M3 heat-set inserts
- USB cable and a 5 V, 1 A supply

**No soldering:** the servo and the LED plug straight onto the header pins.

## Firmware

Flash it from your browser at [mitchtech.github.io/naughty-nice-meter](https://mitchtech.github.io/naughty-nice-meter/) (Chrome or Edge, USB cable), then set your Wi-Fi in the same dialog. Full guides, wiring diagrams, the Home Assistant package and dashboard, and the parametric source are on GitHub: [github.com/mitchtech/naughty-nice-meter](https://github.com/mitchtech/naughty-nice-meter).

## Notes

- Licensed CC BY-NC-SA 4.0: share and remix with credit, no commercial use.
- Unofficial fan project, not affiliated with or endorsed by Dr. Seuss Enterprises.
