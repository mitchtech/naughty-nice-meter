# Design notes

Background, decisions, change history, verification, and gotchas for the printed parts. For
printing see [printing.md](printing.md), for assembly [assembly.md](assembly.md), and for the
electronics [wiring.md](wiring.md).

## Requirements

- A "naughty or nice" gauge for a child, for Christmas: 3D-printed shell, dial, needle, and stand.
- Turnigy TG9e micro servo drives the needle. An ESP32 dev board controls it, on its own through a
  built-in web page or from Home Assistant.
- Printer: Bambu P2S with AMS (4 colors), so the design uses real multicolor prints, not glued-on
  pieces.
- ESP32 inside the case. Desk or shelf stand. 5-zone dial. Swappable dial face.
- Two looks share one internal design: a vintage VU meter, and a "Whoville"-inspired one
  (stylistic only: lettering, colors, and shapes, no character likeness).
- The Whoville was scaled down to about 75% after the first print of the original design turned
  out bigger than expected. That scaled Whoville is the only version this repository publishes.
  `meter.py` can still build the original-scale Whoville and the VU look (`variant=vu`), but those
  are not published or maintained here.

## How it works

Everything comes from one parametric build123d script, `hardware/cad/meter.py`. Options: `variant=vu|whoville`,
`group=body|face`, plus any value in `PARAMS` through `--set`.

Stack, front to back: front wall with the window | needle on the servo horn | dial face (in a slot)
| servo case top | servo tabs on two U-shaped fins that stand off the back panel | ESP32 on the back
panel | back panel.

- **Servo mount:** the servo screws to two fins on the back panel with its own tab screws (1.8 mm
  pilot holes, 27.5 mm apart), shaft forward, body hanging down from the pivot. The output shaft is
  off-center on the servo body, and the mount puts the shaft exactly on the dial pivot.
- **Needle:** press-fits over the stock single-arm horn (the horn is screwed to the servo). A
  pocket in the back of the needle matches the horn's round hub and arm. The arm keeps it from
  turning. A short tail balances it. The Whoville needle has a heart tip.
- **Swappable face:** a 2.4 mm plate that drops into a slot from the top of the housing. A U-notch
  open at its bottom lets it slide past the servo gear boss with the needle still on. The roof
  (VU: cap) holds it down.
- **Back panel:** held by 4x M3 screws into heat-set inserts in the housing's corner bosses. It
  carries the servo fins, the ESP32 guide rails, the vents, and the USB cable hole.
- **Roof:** sits on a tongue with a 45 degree back face (prints without support), and two 3 mm
  tabs hang down behind the back panel and take its top two screws, so the roof is screwed down
  with the panel instead of resting loose. A short plug on each tab fills the panel's screw
  counterbore, so the clamp is solid plastic and the roof seats in the same place every time. The
  tabs print flat on the bed with the roof's back, plugs up. The
  white snow cap is a separate piece glued on top (see "Why the snow cap is separate"). The spire
  plugs onto a square peg on the roof.
- **Stand:** a tray tilted back 15 degrees with a 6 mm lip all around, a snowdrift across the
  front, and a ballast pocket underneath.
- **Flat stand** (`stand_style=flat`, optional): the house upright in a 6 mm deep rounded tray on
  a 2 mm floor, with the tilted stand's full snowbank across the front (`flat_bank` 5 mm deep). No
  tilt and no ballast pocket.
- **Status LED (`status_led=true`):** a socket behind a white light-pipe lens in the front wall,
  top left seen from the front. A groove under the roof tongue carries the 3 wires over the face.
- **USB (`usb_exit=back`):** the board sits up and inboard to leave 40 mm of room for the plug.
  The cable leaves through a 6.5 mm round hole low in the back panel, right of the servo, slipped
  in through a 5 mm slot from the panel's bottom edge. The housing floor closes the slot.

### Scaling

The published Whoville is built with `needle_len=48` and `face_w=118` (about 75% of the original
design). The dial (radii, labels, ticks) scales by `needle_len / 68`, and the house outline, roof,
spire, and stand scale by the case width. At the original design's dimensions both scales are 1.0.
The depth stays 47 mm because the servo, the ESP32, and its plugs need it, and the needle hub stays
at its original size so it still covers the face notch.

Key positions in the Whoville (assembled coordinates: X right seen from the front, Z up from
the bottom of the housing):

| Feature | Position |
|---|---|
| Needle pivot | X 0, Z 29 mm |
| Face slot / rear cavity width | 118.6 mm |
| Housing (without roof) | 137.3 W x 99.5 H x 47.3 D mm |
| ESP32 area | X -37.2 to +18.8, Z 43.2 to 72.2 |
| USB cable hole center | X +18.75, Z 11.25 (stand lip top is Z 6) |
| Status LED center | X -41.0, Z 85.5 |

### Dial

- 160 degree sweep, 5 zones of 32 degrees: COAL (black band), NAUGHTY (red), OK (white with black
  hatching), NICE and SUPER NICE (green, SUPER NICE with stars). Ticks every 8 degrees.
- Title "NICE-O-METER" sits 23 mm above the pivot (scaled with the dial). It aims for 14 mm tall
  and shrinks to fit 62 mm (scaled) between the COAL and SUPER NICE labels. The Grinched font is
  wide, so on the Whoville it ends up smaller than 14 mm.
- An optional second line (`title_1`, for example a name) exists but is empty by default.
- Lettering font: "Grinched" by Sharkshock (`font_whoville`, not included; see [printing.md](printing.md#rebuilding-from-source)). In that font "NICE" reads
  like "MCE", so an extra gap goes between N and I only (`whoville_tracking`, 0.08 x font size).

### Colors

AMS slots 1 white, 2 black, 3 red, 4 green (Bambu PETG Basic). Each color is its own body sharing
the same coordinates. `multicolor.py` merges them into one object per piece with the right
filament per part, one plate per group:

| Plate | Pieces | Color |
|---|---|---|
| 1 | housing | green body, red and white candy stripes along the bezel, white LED lens |
| 2 | dial face | white base, black, red, green inlays |
| 3 | roof, needle | red |
| 4 | back panel | green |
| 5 | stand, snow cap, spire | white |

The housing and face print face-down on the textured plate, with color inlays 0.6 mm deep (1 mm
at the LED lens), so color changes stay in the first few layers.

## Change history

In order:

1. First design: VU and Whoville variants, each color exported as a separate STL.
2. Multicolor: each variant became one Bambu project with merged multicolor objects and one plate
   per group, instead of a pile of loose per-color pieces.
3. Whoville plate colors fixed: "roof and needle" red, "panel and spire" green. Single-part
   objects were printing in slot 1 (see "Bambu gotchas").
4. Snow cap split from the roof into its own white piece (it forced a color change on every layer,
   an 11 hour plate).
5. USB power cable moved from the side notch to a slot in the back panel; WS2812 light-pipe status
   LED added at the top left.
6. Whoville scaled to about 75% after the first print of the original design came out bigger than expected.
7. "NICE" spacing: an extra gap between N and I only, tuned down twice to 0.08 x font size.
8. Whoville center zone label changed from "MEH" to "OK" (the VU keeps MEH).
9. Needle hub loosened: the first printed needle was very slightly too tight on the round hub of
   the horn. The hub part of the pocket got 0.1 mm more per side (`clear_hub`), leaving the arm fit
   alone. Pocket hub is now 7.44 mm across (was 7.24).
10. Name removed from the dial; title made larger and lower and auto-fit between the side labels.
11. USB cable hole moved from mid-height near the right edge to the bottom edge, right of the
    servo, with its slot opening down to the panel's bottom edge. Raised just enough to clear the
    stand's back lip.
12. Spire changed from green to white (snow) and moved to the stand and snow cap plate.
13. Roof screwed down: two 3 mm tabs hang down behind the back panel and take its top two
    screws (M3 x 12), instead of the roof resting loose on its tongue.

## Verification

- Every build checks key dimensions against the geometry: housing size, face slot width (118.6
  mm) and thickness (3.0 mm), servo fin gap (23.6 mm), face notch width (13.2 mm), face size. All
  pass. All pieces are watertight and fit the P2S bed.
- Assembly interference checks: the needle clears the housing and face through +/-84 degrees,
  the face slides out past the hub, the servo, panel, and roof don't collide, and the board, USB
  plug, and LED fit.
- Measured on the built meshes: the needle pocket hub is 7.43 mm across; the new USB hole and its
  slot go through the panel and the old hole position is solid.
- All plates slice in Bambu Studio without supports.

### Warnings in report.json, explained

- **"separate bodies"** on `housing_red`, `housing_white`, and the face color STLs: these are the
  inlay stripes and letters. They are many small pieces by design and only print as part of the
  merged multicolor object.
- **"thinner than 0.8 mm"** on the inlays: they are 0.6-1 mm thick sheets by design. On the roof
  and snow cap: the tapered tips of the roof edges.
- **"overhang/ceiling"** on the housing, back panel, and coupon: short bridged spans; the slicer
  handles them without supports.

## Bambu gotchas

- **Single-filament plates sliced by the Bambu Studio command line** get the right filament in
  the G-code but are tagged as slot 1 in the plate metadata, which the printer's AMS mapping reads.
  So only the unsliced `p2s.3mf` is shipped; slice it in the Bambu Studio app.
- **Objects with a single part** ignore the part's filament and use the object's own (slot 1 if
  unset). `multicolor.py` sets the object-level filament to fix this.
- **Merging per-color STLs** uses the Bambu Studio CLI `--load-assemble-list`: `assemble_index`
  starts at 1 (0 means don't merge), and `pos_x/y/z` is a plain translation of the STL's own
  coordinates, so pieces built in shared coordinates stay registered.
- **Keep color changes in the first layers.** A color that runs the full height of a piece (like
  the snow on the roof) forces a filament swap on every layer.

### Why the snow cap is separate

Printed as part of the roof, the white snow ran up the full height of the red roof, which meant an
AMS swap on every layer: about 11 hours for that one plate. As its own white piece it prints with
the stand, and a few dots of CA glue hold it on.

## build123d gotchas hit while building this

- Polygons drawn clockwise extrude in the wrong direction. `poly()` in `meter.py` reorders points
  counterclockwise.
- Letters that touch (T and Y in NAUGHTY) make non-manifold meshes. Glyphs are nudged 0.15 mm
  apart.
- A true `Sphere` tessellates with an open pole. The spire ball is lofted from circles instead.
- A loop variable named `k` once shadowed the dial scale `k` and blew up the face. Loop variables
  are `j` now.
- In zsh, `$S` with several options is not split into words; use `${=S}`.

## Open items

1. Servo and horn dimensions are published SG90-class numbers, not measured on a TG9e. Print the
   coupon and adjust the `servo_*` and `horn_*` values if anything doesn't fit.
2. Other ESP32 boards: the case is sized for a 38-pin DevKitC (56 x 29 mm). For other boards,
   caliper and set `board_l`, `board_w`, and `board_standoff` (reprint only the back panel).
