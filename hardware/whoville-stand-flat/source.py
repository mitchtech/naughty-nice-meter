"""Nice-O-Meter: a servo-driven "naughty or nice" gauge for a Turnigy TG9e and an ESP32 dev board.

Two looks share one internal core (servo mount, needle, swappable dial face, ESP32 bay):
  variant=vu        vintage VU meter: black box, cream dial, pinstripe, flat crown cap
  variant=whoville  Seussian lopsided house: candy-stripe bezel, snowy crooked roof, bent spire

Coordinates while modeling (assembled): X = width (+ right), Y = depth (0 = front face, + back),
Z = up (0 = bottom of the housing). Each piece is turned into its print orientation at the end.

Stack, front to back: front wall | needle + horn | dial face (slides down a slot from the top)
| servo case top | servo tabs on two U-fins that stand off the back panel | ESP32 on the back panel.
The face has a U-notch open at the bottom, so it slides past the servo gear boss without
taking the needle off. Lift the cap (or unscrew the roof), pull the face up, drop a new one in.

group=body builds the housing, its color inlays, back panel, cap/roof, needle, stand (and spire).
group=stand builds only the stand (with stand_style=flat: the low upright shoe).
group=face builds the dial face as one STL per color, sharing coordinates: import them together
into Bambu Studio and answer "Yes" to "load as a single object with multiple parts".
"""

import math
import os

from build123d import (Align, Axis, Box, Circle, Cylinder, Keep, Plane, Polygon, Pos, Rectangle,
                       RectangleRounded, Rot, Sketch, Text, chamfer, extrude, loft, offset, split)

PARAMS = {
    "variant": "vu",  # "vu" or "whoville"
    "group": "body",  # "body" (housing and friends), "face" (multicolor dial), or "stand" (stand only)
    # Turnigy TG9e (published SG90-class numbers; caliper yours and update)
    "servo_l": 23.0,  # body length along the mounting tabs
    "servo_w": 12.2,  # body width
    "servo_h": 22.7,  # base to case top (not counting the gear boss)
    "servo_tab_span": 32.0,  # tab tip to tab tip
    "servo_tab_t": 2.5,  # tab thickness
    "servo_case_above_tab": 4.3,  # tab top surface to case top
    "servo_tip_above_tab": 11.1,  # tab top surface to the tip of the output spline
    "servo_shaft_from_end": 5.9,  # output shaft center to the near end of the body
    "servo_hole_pitch": 27.5,  # tab screw hole spacing
    "servo_pilot_d": 1.8,  # pilot for the included self-tapping tab screws
    "servo_boss_d": 12.2,  # widest part of the gear boss that pokes through the face
    "servo_wire_room": 6.0,  # free space behind the servo base for the cable bend
    # Stock single-arm horn (caliper yours: the needle press-fits over it)
    "horn_hub_d": 7.0,  # round center of the arm, seen from the front
    "horn_arm_len": 15.5,  # shaft center to the arm tip
    "horn_arm_w0": 5.5,  # arm width at the hub
    "horn_arm_w1": 3.8,  # arm width at the tip
    "horn_arm_t": 1.6,  # flat arm thickness
    "horn_over_tip": 1.0,  # horn front face sits this far past the spline tip
    "horn_screw_head_d": 4.6,
    "horn_screw_head_h": 1.5,
    # Needle
    "needle_len": 68.0,  # pivot to tip
    "needle_w0": 4.0,  # blade width at the hub
    "needle_w1": 1.6,  # blade width before the tip shape
    "needle_t": 1.6,  # blade thickness
    "needle_hub_r": 8.0,  # hub disc radius (hides the face notch)
    "needle_cap": 1.0,  # plastic left over the horn screw head
    "needle_tail": 12.0,  # counterweight tail length
    "needle_clear": 1.5,  # needle hub front to the front wall
    "clear_press": 0.12,  # per side, needle pocket over the horn
    "clear_hub": 0.1,  # extra per side on the round hub of the pocket only (first print was too tight there)
    # Dial face
    "face_w": 160.0,
    "face_t": 2.4,
    "face_gap": 0.5,  # face back to servo case top
    "inlay": 0.6,  # color inlay depth (3 layers)
    "sweep_deg": 160.0,  # needle travel; set servo min/max pulses to match
    "pivot_h": 26.0,  # inside floor to the needle pivot
    # dial layout below is for a 68 mm needle; radii, label sizes and ticks scale with needle_len
    "label_r": 50.0,
    "label_fs": 8.0,  # zone label font size
    "band_r0": 59.0,
    "band_r1": 65.0,
    "title_1": "",  # optional small line under the title, e.g. a name; empty = none
    "title_2": "NICE-O-METER",
    "title_1_fs": 7.0,
    "title_2_fs": 14.0,  # shrinks if needed to fit title_2_max_w
    "title_2_max_w": 62.0,  # widest the title can be between the COAL and SUPER NICE labels (scales with the dial)
    "title_1_z": 19.5,  # text center above the pivot (scales with the dial)
    "title_2_z": 23.0,
    "font_vu": "/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf",
    "font_whoville": "~/Library/Fonts/GrinchedRegular.otf",
    "whoville_tracking": 0.08,  # extra gap between N and I in "NICE", x font size (Grinched runs them together)
    # Housing
    "front_t": 3.0,
    "wall": 3.0,
    "floor_t": 3.0,
    "lip": 2.0,  # step in front of the face that keeps it from falling forward
    "rib_lip": 1.5,  # rib behind the face
    "rib_t": 2.0,
    "clear_slide": 0.3,  # per side, face in its slot
    "clear_snug": 0.2,  # per side, back panel, cap tongue
    "win_top_margin": 6.0,  # window top above the needle tip
    "win_side_margin": 6.0,
    "win_below_pivot": 4.0,
    "top_margin": 8.0,  # window top to the inside top
    "whoville_extra_h": 12.0,  # Whoville is taller for its pointy window
    "bevel": 1.5,  # window edge chamfer
    "tongue_h": 4.0,  # cap tongue depth into the top opening
    "esp_stack": 30.0,  # face back to back panel: ESP32, header pins, dupont plugs
    # Back panel and screws (4x M3 x 8 into heat-set inserts)
    "panel_t": 3.0,
    "boss_s": 9.0,
    "insert_d": 4.0,
    "insert_depth": 7.0,
    "screw_d": 3.4,
    "cbore_d": 6.2,
    "cbore_h": 1.4,
    "fin_h": 6.0,  # servo fin height along Z
    "fin_leg_t": 3.0,
    "fin_bar_t": 5.0,
    # ESP32 bay (unknown board: caliper it and set these; board sticks to the panel with foam tape)
    "board_l": 56.0,
    "board_w": 29.0,
    "board_t": 1.6,
    "board_standoff": 4.2,  # back panel to board component side (module can + tape)
    "usb_hole_w": 13.0,
    "usb_hole_h": 9.0,
    "guide_t": 1.6,
    "usb_exit": "side",  # "side": plug through a notch in the right wall; "back": cable out a slot in the back panel
    "usb_plug_room": 40.0,  # usb_exit=back: board end to right wall, room for the plug and the cable bend
    "usb_cable_d": 6.5,  # usb_exit=back: round hole the cable sits in
    "usb_slot_w": 5.0,  # usb_exit=back: slot from the panel's bottom edge to the hole, to slip the cable in
    "usb_hole_gap": 6.0,  # usb_exit=back: servo fin leg to the cable hole edge, right of the servo
    "usb_hole_lip_gap": 2.0,  # usb_exit=back: cable clears the stand's back lip by this much
    # Status LED: WS2812 behind a white light-pipe lens in the front wall, top left seen from the front
    "status_led": False,
    "led_in": 18.3,  # center, in from the inside left wall (seen from the front)
    "led_drop": 10.0,  # center, below the top of the face slot
    "led_lens_d": 8.0,
    "led_lens_t": 1.0,  # white lens thickness at the front surface; light shows through it
    "led_pcb": 10.4,  # socket opening for the WS2812 breakout (fits 10 mm round or square boards)
    "led_socket_h": 2.5,  # socket wall height behind the front wall
    "led_wire_w": 6.0,  # groove under the cap tongue that carries the LED wires over the face
    "led_wire_h": 2.5,
    # Cap / roof
    "cap_h": 8.0,
    "cap_r": 6.0,
    "snow_t": 3.0,
    "peg_s": 6.0,  # spire peg, square seen end-on, turned 45 degrees
    "peg_len": 10.0,
    "clear_peg": 0.2,
    "roof_ear_w": 12.0,  # Whoville roof tabs that hang down the back over the top back-panel screws
    "roof_plug_h": 1.2,  # plug on each tab that fills the panel's counterbore (shallower than cbore_h)
    "clear_plug": 0.2,  # per side, plug in the counterbore
    # Stand
    "tilt_deg": 15.0,
    "stand_lip": 6.0,
    "stand_wall": 3.0,
    "stand_base": 12.0,  # minimum thickness under the tray at the back
    "ballast_h": 12.0,  # pocket under the housing for coins or steel shot
    "foot_chamfer": 0.4,
    # Flat stand (stand_style=flat): the house stands upright in a low snowy shoe, no tilt or ballast
    "stand_style": "drift",  # "drift": tilted tray with a snowdrift and ballast pocket; "flat": low upright shoe
    "flat_base": 2.0,  # floor under the housing
    "flat_lip": 4.0,  # wall height above the floor that grips the housing
    "flat_r": 4.0,  # outer corner radius, seen from above
    "flat_bank": 5.0,  # snowbank depth in front of the front wall (the tilted stand's drift, full height)
}

ZONES = [("COAL",), ("NAUGHTY",), ("MEH",), ("NICE",), ("SUPER", "NICE")]
ZONES_WHOVILLE = [("COAL",), ("NAUGHTY",), ("OK",), ("NICE",), ("SUPER", "NICE")]


# --------------------------------------------------------------------------- helpers


class G:
    """Derived positions, from the params."""

    def __init__(self, p):
        self.who = p.variant == "whoville"
        self.c = p.clear_slide
        self.Ws = p.face_w + 2 * self.c  # slot / rear cavity width
        self.Wo = self.Ws + 2 * p.wall
        self.hw = self.Wo / 2
        self.k = p.needle_len / 68.0  # dial scale (1.0 = full size)
        self.sx = self.hw / 83.3  # body scale for the Whoville outline, roof, spire and stand (1.0 = full size)
        self.Hi = (p.pivot_h + p.needle_len + p.win_top_margin + p.top_margin
                   + (p.whoville_extra_h * self.k if self.who else 0))
        self.Ho = p.floor_t + self.Hi
        self.pz = p.floor_t + p.pivot_h
        self.F = (p.front_t + p.needle_clear + p.horn_screw_head_h + p.needle_cap + p.horn_over_tip
                  + p.servo_tip_above_tab - p.servo_case_above_tab - p.face_gap - p.face_t)
        self.Yct = self.F + p.face_t + p.face_gap  # servo case top
        self.Ytt = self.Yct + p.servo_case_above_tab  # tab top surface
        self.Yfin = self.Ytt + p.servo_tab_t  # tab underside = fin tips
        self.Ytip = self.Ytt - p.servo_tip_above_tab
        self.Yhf = self.Ytip - p.horn_over_tip  # horn front face
        self.Ynb = self.Yhf + p.horn_arm_t  # needle back face
        self.Ynf = self.Yhf - p.horn_screw_head_h - p.needle_cap  # needle hub front face
        self.Yb = max(self.F + p.face_t + p.esp_stack, self.Yct + p.servo_h + p.servo_wire_room)
        self.D = self.Yb + p.panel_t
        self.face_h = self.Hi - p.tongue_h - self.c
        self.half = p.sweep_deg / 2
        # servo body runs down from the shaft
        self.s_top = self.pz + p.servo_shaft_from_end
        self.s_bot = self.pz - (p.servo_l - p.servo_shaft_from_end)
        zc = (self.s_top + self.s_bot) / 2
        self.hole_hi, self.hole_lo = zc + p.servo_hole_pitch / 2, zc - p.servo_hole_pitch / 2
        # ESP32 on the lower right of the back panel, USB end against the right wall
        if p.usb_exit == "back":  # board moves inboard (plug room) and up, above the upper servo fin
            self.bx1 = self.Ws / 2 - 0.5 - p.usb_plug_room
            self.bz0 = self.s_top + 0.3 + p.fin_h + 2
        else:
            self.bx1 = self.Ws / 2 - 0.5
            self.bz0 = p.floor_t + p.boss_s + 2
        self.bx0 = self.bx1 - p.board_l
        # usb_exit=back cable hole: right of the servo fins, high enough to clear the stand's back lip
        self.usb_x = p.servo_w / 2 + 0.4 + p.fin_leg_t + p.usb_hole_gap + p.usb_cable_d / 2
        self.usb_z = p.stand_lip + p.usb_hole_lip_gap + p.usb_cable_d / 2
        self.led_z = self.Ho - p.tongue_h - p.led_drop
        self.led_x = -(self.Ws / 2 - p.led_in)
        self.peak_x = PEAK_X * self.sx
        self.bz1 = self.bz0 + p.board_w
        self.font = os.path.expanduser(p.font_whoville if self.who else p.font_vu)
        self.spacing = ("NICE", p.whoville_tracking) if self.who else ("", 0.0)
        self.zones = ZONES_WHOVILLE if self.who else ZONES


def slab(sk, y0, y1, z=0.0):
    """Extrude a front-view sketch (sketch x -> X, sketch y -> Z) between depths y0 and y1."""
    return Pos(0, y1, z) * Rot(90, 0, 0) * extrude(sk, y1 - y0)


def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def poly(pts):
    """Polygon face; points are reordered counterclockwise so the face normal is +Z and
    extrude() always goes the same way."""
    pts = list(pts)
    area = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1]
               for i in range(len(pts)))
    return Polygon(*(pts if area > 0 else pts[::-1]), align=None)


def prism_yz(pts, x0, x1):
    """Extrude a side-view polygon (pts are (y, z)) from x0 to x1."""
    plane = Plane(origin=(x0, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
    return extrude(plane * poly(pts), x1 - x0)


def catmull(pts, n=10):
    """Smooth open curve through pts (Catmull-Rom), endpoints included."""
    ext = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        for k in range(n):
            t = k / n
            out.append(tuple(0.5 * (2 * p1[j] + (-p0[j] + p2[j]) * t
                                    + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t ** 3) for j in (0, 1)))
    out.append(pts[-1])
    return out


def polar(r, a):
    """Dial angle a in degrees, 0 = straight up, positive = clockwise (toward NICE)."""
    return (r * math.sin(math.radians(a)), r * math.cos(math.radians(a)))


def sector(r0, r1, a0, a1, step=2.0):
    n = max(2, int(abs(a1 - a0) / step) + 1)
    angs = [a0 + (a1 - a0) * i / (n - 1) for i in range(n)]
    return poly([polar(r1, a) for a in angs] + [polar(r0, a) for a in reversed(angs)])


def star(r, rin=None):
    rin = rin or r * 0.45
    return poly([polar(r if i % 2 == 0 else rin, i * 36) for i in range(10)])


def _run(s, fs, font):
    """A run of text in the font's own spacing, left edge at x = 0, baseline kept. Glyphs that only
    touch (tight kerning) make a non-manifold mesh, so each glyph is nudged 0.15 mm apart."""
    faces = sorted(Text(s, font_size=fs, font_path=font, align=(Align.MIN, Align.NONE)).faces(),
                   key=lambda f: f.bounding_box().min.X)
    out = None
    for i, f in enumerate(faces):
        sk = Sketch() + Pos(i * 0.15, 0) * f
        out = sk if out is None else out + sk
    return Pos(-out.bounding_box().min.X, 0) * out


def text(s, fs, font, spaced="", tracking=0.0):
    """Centered text. In each occurrence of the word `spaced`, an extra gap of tracking x font size
    goes after its first letter (Grinched runs the N and I of "NICE" together); everything else
    keeps the font's spacing."""
    if not (spaced and tracking > 0 and spaced in s):
        bb = _run(s, fs, font).bounding_box()
        return Pos(-(bb.min.X + bb.max.X) / 2, -(bb.min.Y + bb.max.Y) / 2) * _run(s, fs, font)
    parts, rest = [], s
    while spaced in rest:  # cut after the first letter of each occurrence: "N" | "ICE-O-METER"
        i = rest.index(spaced) + 1
        parts.append(rest[:i])
        rest = rest[i:]
    parts.append(rest)
    out, cursor = None, 0.0
    for part in filter(None, parts):
        sk = _run(part, fs, font)
        out = Pos(cursor, 0) * sk if out is None else out + Pos(cursor, 0) * sk
        cursor += sk.bounding_box().max.X + tracking * fs
    bb = out.bounding_box()
    return Pos(-(bb.min.X + bb.max.X) / 2, -(bb.min.Y + bb.max.Y) / 2) * out


def to_front_down(s, y0=0.0):
    """Print with the front face (Y = y0) on the bed."""
    return Pos(0, 0, -y0) * Rot(90, 0, 0) * s


def to_back_down(s, y1):
    """Print with the face at Y = y1 on the bed."""
    return Pos(0, 0, y1) * Rot(-90, 0, 0) * s


# --------------------------------------------------------------------------- front-view shapes


def outline(p, g):
    """Housing front outline, (x, z)."""
    hw, Ho = g.hw, g.Ho
    if not g.who:
        r = 4.0
        return Pos(0, Ho / 2) * RectangleRounded(g.Wo, Ho, r) + Pos(0, Ho * 3 / 4) * Rectangle(g.Wo, Ho / 2)
    s, f = g.sx, Ho / 123.0  # offsets drawn for the full-size body
    right = catmull([(hw + 4 * s, 0), (hw + 8 * s, 30 * f), (hw + 5 * s, 70 * f), (hw + 2.5 * s, Ho - 15 * f),
                     (hw + 3 * s, Ho)])
    left = catmull([(-hw - 3 * s, Ho), (-hw - 6 * s, Ho - 30 * f), (-hw - 9 * s, 45 * f), (-hw - 4 * s, 12 * f),
                    (-hw - 6 * s, 0)])
    return poly(right + left)


def foot_x(p, g):
    return (-g.hw - 6 * g.sx, g.hw + 4 * g.sx) if g.who else (-g.hw, g.hw)


def window(p, g):
    L, pz = p.needle_len, g.pz
    if not g.who:
        wx = L * math.sin(math.radians(g.half)) + p.win_side_margin
        z0, z1 = pz - p.win_below_pivot, pz + L + p.win_top_margin
        return Pos(0, (z0 + z1) / 2) * RectangleRounded(2 * wx, z1 - z0, 8)
    R = L + 7
    pts = []
    for i in range(85):
        a = 84 - 168 * i / 84
        r = R + 10 * g.k * math.exp(-((a + 12) / 18) ** 2)  # pointy, off-center Seussian top
        x, z = polar(r, a)
        pts.append((x, pz + z))
    x_end = pts[0][0]
    pts = [(-x_end, pz - p.win_below_pivot), (x_end, pz - p.win_below_pivot)] + pts
    return offset(offset(poly(pts), -2), 2)


def roof_profile(p, g):
    """Whoville roof front profile; z measured from the housing top."""
    hw = g.hw
    s = g.sx
    pts = [(8, 0), (12, 4), (2, 9)]
    mid = [(45, 20), (5, 33), (-17, 48), (-20, 54), (-30, 54), (-36, 46), (-62, 26)]
    chain = catmull([(hw + a * s, b * s) for a, b in pts] + [(a * s, b * s) for a, b in mid]
                    + [(-hw - a * s, b * s) for a, b in ((2, 11), (12, 5), (8, 0))], n=8)
    return poly(chain)


PEAK_X = -25.0


def peak_top(p, g):
    """Height of the roof surface at the spire position."""
    return g.Ho + (roof_profile(p, g) & Pos(g.peak_x, 100) * Rectangle(0.5, 400)).bounding_box().max.Y


# --------------------------------------------------------------------------- dial face


def dial_layers(p, g):
    """Front-view sketches of each color, origin at the pivot."""
    font = g.font
    h, nz = g.half, len(g.zones)
    zw = p.sweep_deg / nz
    edges = [-h + zw * i for i in range(nz + 1)]
    k = g.k
    r0, r1 = p.band_r0 * k, p.band_r1 * k
    lr, lfs = p.label_r * k, p.label_fs * k
    black, red, green = [], [], []
    band_color = [black, red, None, green, green]  # middle zone (MEH / OK) stays white
    for i, zone in enumerate(g.zones):
        if band_color[i] is not None:
            band_color[i].append(sector(r0, r1, edges[i], edges[i + 1]))
        mid = (edges[i] + edges[i + 1]) / 2
        if len(zone) == 1:
            x, z = polar(lr, mid)
            black.append(Pos(x, z) * Rot(0, 0, -mid) * text(zone[0], lfs, font, *g.spacing))
        else:
            for line, dr in zip(zone, (4.0 * k, -4.0 * k)):
                x, z = polar(lr + dr, mid)
                black.append(Pos(x, z) * Rot(0, 0, -mid) * text(line, lfs * 0.9, font, *g.spacing))
    # middle zone: white with black hatching
    meh = sector(r0, r1, edges[2], edges[3])
    hatch = None
    for j in range(-12, 13):
        bar = Pos(j * 3.0, (r0 + r1) / 2) * Rot(0, 0, 35) * Rectangle(1.0, 30)
        hatch = bar if hatch is None else hatch + bar
    black.append(meh & hatch)
    # stars on the SUPER NICE band
    for a in (edges[4] + zw * 0.25, edges[4] + zw * 0.75):
        x, z = polar((r0 + r1) / 2, a)
        black.append(Pos(x, z) * Rot(0, 0, -a) * star(2.6 * k))
    # scale line and ticks
    black.append(sector(r1 - 0.3, r1 + 1.0, -h - 0.4, h + 0.4, step=1.0))
    nt = 20
    for j in range(nt + 1):
        a = -h + p.sweep_deg * j / nt
        major = j % (nt // nz) == 0
        ln, w = (7.0 * k, 1.2) if major else (4.0 * k, 0.9)
        x, z = polar(r1 + 0.5 + ln / 2, a)
        black.append(Pos(x, z) * Rot(0, 0, -a) * Rectangle(w, ln))
    for s, fs, z in ((p.title_1, p.title_1_fs, p.title_1_z), (p.title_2, p.title_2_fs, p.title_2_z)):
        if s:
            fs = max(fs * k, 5.0)
            if s == p.title_2:  # shrink to fit between the side labels
                bb = text(s, fs, font, *g.spacing).bounding_box()
                fs = min(fs, fs * p.title_2_max_w * k / (bb.max.X - bb.min.X))
            black.append(Pos(0, z * k) * text(s, fs, font, *g.spacing))

    def union(items):
        out = items[0]
        for it in items[1:]:
            out = out + it
        return out

    b = union(black)
    return {"black": b, "red": union(red) - b, "green": union(green) - b}


def face_outline(p, g):
    """Face plate front view, origin at the pivot, with the notch for the servo gear boss."""
    z0 = -p.pivot_h
    plate = Pos(0, z0 + g.face_h / 2) * Rectangle(p.face_w, g.face_h)
    rn = p.servo_boss_d / 2 + 0.5
    notch = Circle(rn) + Pos(0, (z0 - 1) / 2) * Rectangle(2 * rn, -z0 + 1)
    return plate - notch


def face_pieces(p, g):
    y0, y1 = g.F, g.F + p.face_t
    layers = dial_layers(p, g)
    pieces = {}
    color_solids = {k: slab(v, y0, y0 + p.inlay, g.pz) for k, v in layers.items()}
    plate = slab(face_outline(p, g), y0, y1, g.pz)
    for s in color_solids.values():
        plate = plate - s
    pieces["face"] = plate
    for k, s in color_solids.items():
        pieces[f"face_{k}"] = s
    return pieces


# --------------------------------------------------------------------------- housing


def housing(p, g):
    c, Ws, F, Ho, D = g.c, g.Ws, g.F, g.Ho, g.D
    body = slab(outline(p, g), 0, D)
    for ch in (p.foot_chamfer, p.foot_chamfer * 0.5):  # OCC sometimes refuses the faceted outline at full size
        try:
            body = chamfer(body.edges().group_by(Axis.Y)[0], ch)
            break
        except ValueError:
            continue
    top = Ho + 5
    lip, rl = p.lip, p.rib_lip
    ys0, ys1 = F - c, F + p.face_t + c
    cav = [
        box(-Ws / 2 + lip, Ws / 2 - lip, p.front_t, ys0 + 0.01, p.floor_t + lip, top),  # needle zone
        box(-Ws / 2, Ws / 2, ys0, ys1, p.floor_t, top),  # face slot
        box(-Ws / 2 + rl, Ws / 2 - rl, ys1 - 0.01, ys1 + p.rib_t + 0.01, p.floor_t + rl, top),  # rib
        box(-Ws / 2, Ws / 2, ys1 + p.rib_t, D + 1, p.floor_t, top),  # rear bay
        box(-Ws / 2, Ws / 2, p.front_t, g.Yb, Ho - p.tongue_h, top),  # cap tongue opening
    ]
    for cv in cav:
        body = body - cv
    # corner bosses for the back panel screws, undersides at 45 degrees for front-down printing
    s, L = p.boss_s, p.boss_s + p.insert_depth
    y0 = g.Yb - L
    for sx in (-1, 1):
        for zb in (p.floor_t, Ho - p.tongue_h - s):
            xw = sx * Ws / 2
            blk = box(min(xw, xw - sx * s), max(xw, xw - sx * s), y0, g.Yb, zb, zb + s)
            blk = split(blk, bisect_by=Plane(origin=(xw, y0, 0), z_dir=(sx, 1, 0)), keep=Keep.TOP)
            body = body + blk
            hole = Pos(xw - sx * s / 2, g.Yb - p.insert_depth / 2 + 0.5, zb + s / 2) * Rot(90, 0, 0) * \
                Cylinder(p.insert_d / 2, p.insert_depth + 1)
            body = body - hole
    if p.usb_exit == "side":  # USB access notch in the right wall, open to the back edge
        zc = (g.bz0 + g.bz1) / 2
        yu = g.Yb - p.board_standoff - p.board_t - 4
        body = body - box(Ws / 2 - 1, g.Wo / 2 + 20, yu, D + 1, zc - p.usb_hole_w / 2, zc + p.usb_hole_w / 2)
    if p.status_led:  # socket for the WS2812 breakout on the inside of the front wall
        w = 1.2
        frame = Rectangle(p.led_pcb + 2 * w, p.led_pcb + 2 * w) - Rectangle(p.led_pcb, p.led_pcb)
        body = body + Pos(g.led_x, 0, 0) * slab(frame, p.front_t - 0.01, p.front_t + p.led_socket_h, g.led_z)
        body = body - Pos(g.led_x, 0, 0) * slab(Circle(p.led_lens_d / 2), p.led_lens_t - 0.01, p.front_t + 0.01, g.led_z)
    # window with a bevel on the front edge
    win = window(p, g)
    body = body - slab(win, -1, p.front_t + 1)
    wb = win.bounding_box()
    edges = [e for e in body.edges() if abs(e.center().Y) < 1e-3
             and wb.min.X - 0.5 < e.center().X < wb.max.X + 0.5 and wb.min.Y - 0.5 < e.center().Z < wb.max.Y + 0.5]
    try:
        body = chamfer(edges, p.bevel)
    except Exception:  # OCC can refuse a chamfer on a faceted outline; the window still works without it
        pass
    pieces = {}
    if g.who:
        bw = 8 * g.k  # band outer offset from the window
        ring = offset(win, bw) - offset(win, p.bevel + 0.5)
        # candy stripes: skewed quads stepped along the band's center line, equal spacing
        mid = offset(win, (bw + p.bevel + 0.5) / 2).wire()
        n, hw_, skew = round(56 * g.k), 6.0 * g.k, 2.5 * g.k
        stripes = None
        for k in range(n):
            quad = []
            for t, side in ((k / n, -1), ((k + 0.5) / n, -1), ((k + 0.5) / n, 1), (k / n, 1)):
                pt, tg = mid.position_at(t), mid.tangent_at(t)
                nx, nz = tg.Y, -tg.X
                quad.append((pt.X + side * (nx * hw_ + tg.X * skew), pt.Y + side * (nz * hw_ + tg.Y * skew)))
            q = poly(quad)
            stripes = q if stripes is None else stripes + q
        inl = {"housing_red": ring & stripes, "housing_white": ring - stripes}
    else:
        inl = {"housing_white": offset(win, p.bevel + 2.6) - offset(win, p.bevel + 1.4)}
    for k, sk in inl.items():
        sol = slab(sk, 0, p.inlay)
        if k == "housing_white" and p.status_led:  # white lens for the status LED
            sol = sol + Pos(g.led_x, 0, 0) * slab(Circle(p.led_lens_d / 2), 0, p.led_lens_t, g.led_z)
        body = body - sol
        pieces[k] = sol
    pieces = {"housing": body, **pieces}
    return pieces


# --------------------------------------------------------------------------- back panel


def servo_fins(p, g, x_half=None):
    """Two U-brackets that hold the servo tabs, standing off the back panel."""
    W = p.servo_w
    xin = W / 2 + 0.4
    xout = xin + p.fin_leg_t
    parts = None
    for zlo, zhi, zh in ((g.s_top + 0.3, g.s_top + 0.3 + p.fin_h, g.hole_hi),
                         (g.s_bot - 0.3 - p.fin_h, g.s_bot - 0.3, g.hole_lo)):
        bar = box(-xout, xout, g.Yfin, g.Yfin + p.fin_bar_t, zlo, zhi)
        legs = (box(-xout, -xin, g.Yfin + p.fin_bar_t - 0.01, g.Yb + 0.01, zlo, zhi)
                + box(xin, xout, g.Yfin + p.fin_bar_t - 0.01, g.Yb + 0.01, zlo, zhi))
        fin = bar + legs
        fin = fin - Pos(0, g.Yfin + p.fin_bar_t / 2, zh) * Rot(90, 0, 0) * Cylinder(p.servo_pilot_d / 2, p.fin_bar_t + 2)
        parts = fin if parts is None else parts + fin
    return parts


def back_panel(p, g):
    cs, Ws, Ho, Yb, D = p.clear_snug, g.Ws, g.Ho, g.Yb, g.D
    panel = box(-Ws / 2 + cs, Ws / 2 - cs, Yb, D, p.floor_t + cs, Ho)
    s = p.boss_s
    for sx in (-1, 1):
        for zb in (p.floor_t, Ho - p.tongue_h - s):
            x, z = sx * (Ws / 2 - s / 2), zb + s / 2
            panel = panel - Pos(x, (Yb + D) / 2, z) * Rot(90, 0, 0) * Cylinder(p.screw_d / 2, p.panel_t + 2)
            panel = panel - Pos(x, D - p.cbore_h / 2 + 0.01, z) * Rot(90, 0, 0) * Cylinder(p.cbore_d / 2, p.cbore_h + 0.02)
    # vents, upper left
    for i in range(6):
        x = -Ws / 2 + 18.3 + i * 6
        z0, z1 = g.pz + 28, min(g.pz + 62, Ho - p.tongue_h - 3)
        if g.bx0 - 4 < x < g.bx1 + 4 and z0 < g.bz1 + 4 and z1 > g.bz0:  # keep vents out from behind the ESP32
            z0 = g.bz1 + 4
        panel = panel - box(x - 1.5, x + 1.5, Yb - 1, D + 1, z0, z1)
    panel = panel + servo_fins(p, g)
    if p.usb_exit == "back":  # cable hole low, right of the servo, with a slot down to the panel's bottom edge
        xh, zh = g.usb_x, g.usb_z
        panel = panel - Pos(xh, (Yb + D) / 2, zh) * Rot(90, 0, 0) * Cylinder(p.usb_cable_d / 2, p.panel_t + 2)
        panel = panel - box(xh - p.usb_slot_w / 2, xh + p.usb_slot_w / 2, Yb - 1, D + 1, p.floor_t - 1, zh)
        # 2 mm pocket so the plug body (thicker than the board standoff) clears the panel
        zb = (g.bz0 + g.bz1) / 2
        panel = panel - box(g.bx1, Ws / 2, Yb - 1, Yb + 2.0, zb - 7, zb + 7)
    # ESP32 guides: two long-edge rails and an end stop at the antenna end
    gh = p.board_standoff + p.board_t * 0.6
    gt, c = p.guide_t, 0.3
    yg = Yb - gh
    panel = panel + box(g.bx0 + 3, g.bx1 - 3, yg, Yb + 0.01, g.bz0 - c - gt, g.bz0 - c)
    panel = panel + box(g.bx0 + 3, g.bx1 - 3, yg, Yb + 0.01, g.bz1 + c, g.bz1 + c + gt)
    panel = panel + box(g.bx0 - c - gt, g.bx0 - c, yg, Yb + 0.01, g.bz0 + 3, g.bz1 - 3)
    return panel


# --------------------------------------------------------------------------- cap / roof


def tongue(p, g):
    cs = p.clear_snug
    y0, y1 = p.front_t + cs, g.Yb - cs
    z0, z1 = g.Ho - p.tongue_h, g.Ho + 0.01
    # back face sloped 45 degrees so the cap prints on its back without a ceiling
    t = prism_yz([(y0, z0), (y1 - p.tongue_h, z0), (y1, z1), (y0, z1)], -g.Ws / 2 + cs, g.Ws / 2 - cs)
    if p.status_led:  # wire groove from the LED over the top of the face to the rear bay
        t = t - box(g.led_x - p.led_wire_w / 2, g.led_x + p.led_wire_w / 2, y0 - 1, y1 + 1, z0 - 1, z0 + p.led_wire_h)
    return t


def cap(p, g):
    if g.who:
        prof = roof_profile(p, g)
        snow = prof - Pos(0, -p.snow_t) * prof
        red = slab(prof - snow, -3, g.D + 3, g.Ho) + tongue(p, g)
        white = slab(snow, -3, g.D + 3, g.Ho)
        # diamond peg for the spire, part of the red roof, passing up through a hole in the snow
        top = peak_top(p, g)
        z0, z1 = top - p.snow_t - 1, top + p.peg_len
        peg = Pos(g.peak_x, g.D / 2, (z0 + z1) / 2) * Rot(0, 0, 45) * Box(p.peg_s, p.peg_s, z1 - z0)
        hole_s = p.peg_s + 2 * p.clear_peg
        hole = Pos(g.peak_x, g.D / 2, (z0 + z1) / 2) * Rot(0, 0, 45) * Box(hole_s, hole_s, z1 - z0 + 2)
        # two tabs hang down behind the back panel, 3 mm thick like the roof's rear overhang, and take
        # the panel's top two screws (M3 x 12), so the roof screws down instead of sitting loose. A plug
        # on each tab fills the panel's counterbore: the clamp is solid, and it locates the roof.
        s, r = p.boss_s, p.roof_ear_w / 2
        zs = g.Ho - p.tongue_h - s / 2
        ear = Pos(0, (zs + g.Ho + 1) / 2) * Rectangle(2 * r, g.Ho + 1 - zs) + Pos(0, zs) * Circle(r)
        for sx in (-1, 1):
            x = sx * (g.Ws / 2 - s / 2)
            red = red + Pos(x, 0, 0) * slab(ear, g.D, g.D + 3)
            plug_r = p.cbore_d / 2 - p.clear_plug
            red = red + Pos(x, g.D - p.roof_plug_h / 2 + 0.01, zs) * Rot(90, 0, 0) * \
                Cylinder(plug_r, p.roof_plug_h + 0.02)
            red = red - Pos(x, g.D + 1.5, zs) * Rot(90, 0, 0) * Cylinder(p.screw_d / 2, 8)
        # separate pieces: printed together the snow would force a color swap on every layer
        return {"roof": red + peg, "roof_snow": white - hole}
    prof = Pos(0, p.cap_h / 2) * Rectangle(g.Wo, p.cap_h)
    rr = Pos(0, 0) * RectangleRounded(g.Wo, 2 * p.cap_h, p.cap_r)
    prof = prof & rr
    return {"cap": slab(prof, 0, g.D, g.Ho) + tongue(p, g)}


def spire(p, g):
    """Bent Seussian spire, printed upright, with a diamond socket for the roof peg."""
    secs = []
    s = g.sx
    n, H, bend = 8, 48.0 * s, 16.0 * s
    rb = max(7.0 * s, (p.peg_s + 2 * p.clear_peg) * 0.7071 + 2.0)  # keep 2 mm of wall around the socket
    rt, rl = 1.9 * max(s, 0.85), 2.0 * max(s, 0.85)  # ball flare start, loft tip
    for i in range(n + 1):
        t = i / n
        r = rb - (rb - rl) * t
        x = bend * t * t
        secs.append(Plane.XY.offset(H * t) * Pos(x, 0) * Circle(r))
    body = loft(secs)
    tip = Pos(16.0, 0, H)
    # ornament ball lofted from circles (a true sphere tessellates with an open pole), with a
    # 45-degree flare underneath so it prints without support
    R = 4.0 * max(s, 0.85)
    r45 = R * math.cos(math.radians(45))
    zc = H + (r45 - rt) + R * math.sin(math.radians(45))
    rings = [(H - 0.5, rt)]
    for deg in range(-45, 76, 10):
        rings.append((zc + R * math.sin(math.radians(deg)), R * math.cos(math.radians(deg))))
    body = body + Pos(bend, 0, 0) * loft([Plane.XY.offset(z) * Circle(r) for z, r in rings])
    sock = p.peg_s + 2 * p.clear_peg
    body = body - Pos(0, 0, (p.peg_len + 0.5) / 2 - 0.01) * Rot(0, 0, 45) * Box(sock, sock, p.peg_len + 0.5)
    return body


# --------------------------------------------------------------------------- needle


def horn_shape(p, grow=0.0):
    r = p.horn_hub_d / 2 + grow
    w0, w1 = p.horn_arm_w0 / 2 + grow, p.horn_arm_w1 / 2 + grow
    arm = poly([(-w0, 0), (w0, 0), (w1, p.horn_arm_len - w1 + grow), (-w1, p.horn_arm_len - w1 + grow)])
    return Circle(r) + arm + Pos(0, p.horn_arm_len - w1 + grow) * Circle(w1)


def needle(p, g):
    L = p.needle_len
    w0, w1 = p.needle_w0 / 2, p.needle_w1 / 2
    if g.who:
        hr = 4.5 * max(g.k, 0.8)  # heart at the tip
        heart = (Pos(-hr * 0.55, L - hr * 0.9) * Circle(hr * 0.62) + Pos(hr * 0.55, L - hr * 0.9) * Circle(hr * 0.62)
                 + poly([(-hr * 1.13, L - hr * 1.1), (hr * 1.13, L - hr * 1.1), (0, L - hr * 2.6)]))
        blade = poly([(-w0, 0), (w0, 0), (w1, L - hr * 2.2), (-w1, L - hr * 2.2)]) + heart
    else:
        ah, aw = 9.0, 3.2  # arrow head
        blade = poly([(-w0, 0), (w0, 0), (w1, L - ah), (aw, L - ah), (0, L), (-aw, L - ah), (-w1, L - ah)])
    tail = Pos(0, -p.needle_tail / 2) * RectangleRounded(6.0, p.needle_tail, 2.5)
    hub = Circle(p.needle_hub_r) + horn_shape(p, grow=1.4)
    yb, yf_blade, yf_hub = g.Ynb, g.Ynb - p.needle_t, g.Ynf
    sol = slab(blade + tail, yf_blade, yb, g.pz) + slab(hub, yf_hub, yb, g.pz)
    pocket = horn_shape(p, grow=p.clear_press) + Circle(p.horn_hub_d / 2 + p.clear_press + p.clear_hub)
    sol = sol - slab(pocket, yb - p.horn_arm_t, yb + 1, g.pz)
    sol = sol - slab(Circle(p.horn_screw_head_d / 2 + 0.3), yb - p.horn_arm_t - p.horn_screw_head_h, yb, g.pz)
    return sol


# --------------------------------------------------------------------------- stand


def drift_line(p, g, x0, x1):
    """Top edge of the snowdrift across the stand's front, (x, height above the lip)."""
    s, w = g.sx, p.stand_wall
    return catmull([(x0 - w - 2, 0), (x0 + 10 * s, 9 * s), (x0 + 40 * s, 6 * s), (-20 * s, 13 * s),
                    (10 * s, 7 * s), (40 * s, 11 * s), (x1 - 25 * s, 6 * s), (x1 + w + 2, 10 * s)], n=8)


def stand(p, g):
    if p.stand_style == "flat":
        return stand_flat(p, g)
    c, w = p.clear_slide, p.stand_wall
    x0, x1 = foot_x(p, g)
    x0, x1 = x0 - c, x1 + c
    y0, y1 = -c, g.D + c
    deep = 80.0
    blk = box(x0 - w, x1 + w, y0 - w, y1 + w, -deep, p.stand_lip)
    if g.who:  # snowdrift across the front
        drift = poly([(x0 - w - 2, -deep)] + drift_line(p, g, x0, x1) + [(x1 + w + 2, -deep)])
        blk = blk + slab(drift, y0 - w - 5, y0 - w + 0.01, p.stand_lip)
    blk = blk - box(x0, x1, y0, y1, 0, p.stand_lip + 20)
    blk = blk - box(x0 + 15, x1 - 15, 6, g.D * 0.6, -p.ballast_h, 0.01)
    th = p.tilt_deg
    tilted = Rot(-th, 0, 0) * blk
    zt = -(y1 + w) * math.sin(math.radians(th)) - p.stand_base
    tilted = tilted & box(-400, 400, -400, 400, zt, 400)
    return Pos(0, 0, -zt) * tilted


def stand_flat(p, g):
    """Upright stand: a shallow rounded tray with the tilted stand's snowbank across the front."""
    c, w = p.clear_slide, p.stand_wall
    x0, x1 = foot_x(p, g)
    x0, x1 = x0 - c, x1 + c
    y0, y1 = -c, g.D + c
    top = p.flat_base + p.flat_lip
    plan = Pos((x0 + x1) / 2, (y0 + y1) / 2) * RectangleRounded(x1 - x0 + 2 * w, y1 - y0 + 2 * w, p.flat_r)
    blk = extrude(plan, top)
    if g.who:  # snowbank from the floor up to the drift line, in front of and over the front wall
        drift = poly([(x0 - w - 2, -top)] + drift_line(p, g, x0, x1) + [(x1 + w + 2, -top)])
        blk = blk + slab(drift, y0 - w - p.flat_bank, y0 + 0.01, top)
    blk = blk - box(x0, x1, y0, y1, p.flat_base, top + 20)
    try:
        blk = chamfer(blk.edges().group_by(Axis.Z)[0], p.foot_chamfer)
    except ValueError:
        pass
    return blk


# --------------------------------------------------------------------------- build


def build(p):
    g = G(p)
    if p.group == "face":
        return {k: to_front_down(v, g.F) for k, v in face_pieces(p, g).items()}
    if p.group == "stand":
        return {"stand": stand(p, g)}
    out = {k: to_front_down(v) for k, v in housing(p, g).items()}
    out["back_panel"] = to_back_down(back_panel(p, g), g.D)
    for k, v in cap(p, g).items():
        out[k] = to_back_down(v, g.D + (3 if g.who else 0))
    out["needle"] = to_back_down(needle(p, g), g.Ynb)
    out["stand"] = stand(p, g)
    if g.who:
        out["spire"] = spire(p, g)
    return out


def air(part, center, size):
    """Empty space inside a thin probe box centered at center (x, y, z) with size (sx, sy, sz)."""
    probe = Pos(*center) * Box(*size)
    return (probe - part).bounding_box().size


def expect(p, parts):
    g = G(p)
    if p.group == "stand":
        st, c, w = parts["stand"], p.clear_slide, p.stand_wall
        x0, x1 = foot_x(p, g)
        tx, ty = x1 - x0 + 2 * c, g.D + 2 * c
        zl = (p.flat_base if p.stand_style == "flat" else 0) + 1.0  # just above the tray floor
        if p.stand_style != "flat":
            return {}
        inner_x = air(st, ((x0 + x1) / 2, ty / 2 - c, zl), (tx + 2 * w - 0.4, 0.2, 0.2)).X
        inner_y = air(st, ((x0 + x1) / 2, ty / 2 - c, zl), (0.2, ty + 2 * w - 0.4, 0.2)).Y
        return {"stand.size_x": tx + 2 * w + 4, "stand.size_y": ty + 2 * w + p.flat_bank,
                "tray_x": (inner_x, tx), "tray_y": (inner_y, ty)}
    if p.group == "face":
        f = parts["face"]
        # notch width, measured below the pivot (face printed front-down: Y' = -Z)
        nz = -(g.pz - p.pivot_h / 2)
        notch = air(f, (0, nz, p.face_t / 2), (p.servo_boss_d + 6, 0.2, 0.2)).X
        return {"face.size_x": p.face_w, "face.size_y": g.face_h, "face.size_z": p.face_t,
                "notch_w": (notch, p.servo_boss_d + 1.0)}
    h = parts["housing"]
    zmid = -(p.floor_t + g.Hi / 2)  # mid height in print coordinates (Y' = -Z)
    slot_w = air(h, (0, zmid, g.F + p.face_t / 2), (g.Ws + p.wall, 0.2, 0.2)).X
    xs = g.Ws / 2 - p.rib_lip / 2  # inside the side groove, past the lip and the rib
    slot_t = air(h, (xs, zmid, g.F + p.face_t / 2), (0.2, 0.2, p.face_t + 2 * p.lip)).Z
    bp = parts["back_panel"]
    # gap between the two servo fin crossbars (back panel prints back-down: Y' = Z, Z' = D - Y)
    zbar = g.D - g.Yfin - p.fin_bar_t / 2
    fin_gap = air(bp, (4.0, (g.s_top + g.s_bot) / 2, zbar), (0.2, p.servo_l + 4, 0.2)).Y  # off the pilot holes
    out = {"housing.size_x": g.Wo if not g.who else parts["housing"].bounding_box().size.X,
           "housing.size_z": g.D,
           "slot_w": (slot_w, g.Ws),
           "slot_t": (slot_t, p.face_t + 2 * g.c),
           "fin_gap": (fin_gap, p.servo_l + 0.6)}
    return out


def coupon(p):
    """Servo mount slice of the back panel, the needle hub, and a corner of the face with the notch.
    group=stand: the stand's front left corner, to test-fit the housing foot."""
    g = G(p)
    if p.group == "stand":
        x0 = foot_x(p, g)[0]
        return {"corner": stand(p, g) & box(x0 - 20, x0 + 25, -20, 25, -1, 100)}
    bp = back_panel(p, g)
    mount = bp & box(-14, 14, g.Yfin - 1, g.D + 1, g.s_bot - p.fin_h - 4, g.s_top + p.fin_h + 4)
    nd = needle(p, g) & box(-12, 12, -50, 50, g.pz - p.needle_tail - 1, g.pz + 28)
    fc = slab(face_outline(p, g), g.F, g.F + p.face_t, g.pz) & box(-18, 18, -50, 50, p.floor_t - 1, g.pz + 16)
    return {"mount": to_back_down(mount, g.D), "needle_hub": to_back_down(nd, g.Ynb),
            "face_notch": to_front_down(fc, g.F)}
