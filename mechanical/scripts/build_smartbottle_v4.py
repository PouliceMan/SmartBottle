"""
build_smartbottle_v4.py
=======================
SmartBottle v4.0 — only the parts that change vs v3 are rebuilt; Part 2 (diffuser) and the existing
COTS models are reused. Decisions behind each change: mechanical/v3_design_review.md, section 3.

  Part 5  14 mm base: TW102050 LiPo (50x20x10) centred, HX711 (35x22) and TP4056 beside it, ERM pocket
  Part 4  Ø70 spigot (ring ID is 71), real 80 mm VLT-LCS002 load cell through a fixed-end window and a
          live-end U-notch in the wall, bayonet keyways (lift-off stop), 4 insert bosses
  Part 1  adjustable collet: 12 fingers 1.8 mm x 20 mm on a 10 mm threaded band, P3 RH thread,
          bayonet keys, skirt relief channels for the load-cell ends, M4 counterbores for the live end
  Part 1B Ø86 collar, 20° cone: 2 turns (6 mm) squeeze the finger tips 2.2 mm radially
  Part 1C 1 mm TPU liner cup (slotted like the fingers)

Same coordinate conventions as v3 (see build_smartbottle_v3.py). The cradle is modelled directly in
assembly coordinates (origin = table), so its feature heights read as assembly heights.

Cut direction: on Top-type planes `cut(reverse=False)` goes DOWN (-Y) and reverse=True goes UP; the MCP
only auto-flips when the first direction removes nothing, so cuts that start inside material must
pass the right flag.

Usage:  python build_smartbottle_v4.py [cots] [part5] [part4] [part1] [part1c] [part1b] [asm]
"""

import sys
import math

from build_smartbottle_v3 import (Builder, SolidWorksMCPServer, assemble, sk_top,
                                  CAD_DIR, COTS_DIR, H_LED, H_DIFF)

PREFIX = "SmartBottle_v4.0"
EXPORTS_V4 = CAD_DIR / "exports" / "v4"
INSP_V4 = EXPORTS_V4 / "inspection"
DIFFUSER = CAD_DIR / "SmartBottle_v3.0_Part2_DiffuserRing.SLDPRT"   # unchanged, reused

# ── Stack (assembly Y, mm) ────────────────────────────────────────────────
H_BASE = 14.0
Y_LED = H_BASE                      # 14.0
Y_DIFF = Y_LED + H_LED              # 16.8
Y_P4 = H_BASE                       # Part 4 local = assembly - 14
SPIGOT_H = H_LED + H_DIFF           # 5.8
LC_BOTTOM_LOCAL = 8.0               # load-cell underside, Part 4 local
Y_LC = Y_P4 + LC_BOTTOM_LOCAL       # 22.0
LC_H = 12.7                         # VLT-LCS002 80 x 12.7 x 12.7
Y_LC_TOP = Y_LC + LC_H              # 34.7
F = 42.0                            # tumbler floor (cradle, assembly Y)
BAND = 10.0                         # threaded band height
FINGER = 20.0                       # finger (slit) length
Y_TIP = F + BAND + FINGER           # 72.0
PITCH = 3.0
TRAVEL = 2 * PITCH                  # collar travel from first contact to the shoulder stop
Y_COLLAR = F + TRAVEL               # 48.0 — collar shown at first contact (fingers unloaded)

R_BORE = 38.0                       # finger bore Ø76 (liner OD)
R_FINGER = 39.8                     # finger OD
R_BAND = 40.0                       # thread root
R_COLLAR_BORE = 40.1
TAN_CONE = math.tan(math.radians(20.0))

# Part 5 -> Part 4 screws (M3 x 16 into inserts), model (X, Z)
SCREWS = [(20.9, 20.9), (-20.9, 20.9), (-20.9, -20.9), (20.9, -20.9)]
SLIT_ANGLES = [15.0 + 30.0 * i for i in range(12)]
BAYONET_TWIST = 12.0                # degrees, cradle turned -12° to insert, +12° to lock


def sector(r0, r1, th0, th1, step=2.0):
    """Annular sector between model angles th0..th1 (deg, atan2(Z, X)) as Top-type sketch points."""
    n = max(2, int(abs(th1 - th0) / step) + 1)
    angs = [math.radians(th0 + (th1 - th0) * k / (n - 1)) for k in range(n)]
    outer = [(r1 * math.cos(a), -r1 * math.sin(a)) for a in angs]
    inner = [(r0 * math.cos(a), -r0 * math.sin(a)) for a in reversed(angs)]
    return outer + inner


def double_hole(dx, r, yc, n=16):
    """Outline of two overlapping circles (centres ±dx, radius r) as one polygon."""
    a0 = math.acos(dx / r)                      # angle where the circles meet, seen from each centre
    right = [(dx + r * math.cos(t), yc + r * math.sin(t))
             for t in (math.pi - a0 - (2 * math.pi - 2 * a0) * k / n for k in range(n + 1))]
    left = [(-x, y) for x, y in right]
    return right + left[::-1][1:-1]


def radial_slot(angle_deg, r0, r1, width):
    """Rectangle along a radius (sketch angle) — used for collet/liner slits."""
    a = math.radians(angle_deg)
    c, s = math.cos(a), math.sin(a)
    w = width / 2.0
    return [(r * c + sg * w * s, r * s - sg * w * c) for r, sg in ((r0, -1), (r1, -1), (r1, 1), (r0, 1))]


# ═══════════════════════════════════════════════════════════════════════════
# COTS models new in v4 (dimensions from the DeviceMart pages)
# ═══════════════════════════════════════════════════════════════════════════
def build_cots(b: Builder):
    print("\n=== v4 COTS ===")

    def new(name):
        target = COTS_DIR / f"{name}.SLDPRT"
        if target.exists():
            print(f"   [skip] {name} exists")
            return None
        b.t("solidworks_new_part")
        return target

    def finish(target, rgb):
        b.appearance(rgb)
        b.doc.ForceRebuild3(False)
        b.report(target.stem)
        b.hide_reference_geometry()
        b.t("solidworks_save_document", {"path": str(target)})
        b.t("solidworks_close_document")

    # VLT-LCS002 1 kg bar: 80 (Z) x 12.7 x 12.7, M5 pair at -Z (fixed), M4 pair at +Z (live),
    # pairs at 15 mm pitch, inner holes 40 apart, double-hole flexure in the middle.
    tgt = new("COTS_LoadCell_VLT-LCS002")
    if tgt:
        b.sketch("Top"); b.rect(0, 0, 12.7, 80.0); b.done()
        b.extrude(LC_H)
        b.sketch("Top")
        for z in (-35.0, -20.0):
            b.circle(*sk_top(0, z), 2.1)       # M5 tap drill
        for z in (20.0, 35.0):
            b.circle(*sk_top(0, z), 1.65)      # M4 tap drill
        b.done()
        b.cut(LC_H)
        side = b.plane(7.0, ref="Right")
        b.sketch(side)                          # Right-type: sketch x = -Z
        b.poly(double_hole(3.5, 4.5, LC_H / 2))  # union of two Ø9 holes 7 mm apart, one closed outline
        b.done()
        b.cut(14.0, reverse=True)
        finish(tgt, (0.75, 0.77, 0.80))

    tgt = new("COTS_LiPo_TW102050")
    if tgt:
        b.sketch("Top"); b.rect(0, 0, 50.0, 20.0); b.done()
        b.extrude(10.0)
        finish(tgt, (0.65, 0.65, 0.70))

    tgt = new("COTS_HX711_35x22")
    if tgt:
        b.sketch("Top"); b.rect(0, 0, 35.0, 22.0); b.done()
        b.extrude(4.0)
        finish(tgt, (0.1, 0.45, 0.2))


# ═══════════════════════════════════════════════════════════════════════════
# PART 5 — BASEPLATE (OD 86, H 14)
# ═══════════════════════════════════════════════════════════════════════════
def build_part5(b: Builder):
    name = f"{PREFIX}_Part5_Baseplate"
    print(f"\n=== {name} ===")
    b.t("solidworks_new_part")
    b.revolve([(0, 0), (42.0, 0), (43.0, 1.0), (43.0, H_BASE), (0, H_BASE), (0, 0)], H_BASE)
    top = b.plane(H_BASE)

    # TW102050 LiPo 50x20x10 (+ PCM/lead): 56 x 22 x 10.5 pocket, centred
    b.sketch(top); b.rect(*sk_top(0, 0), 56.0, 22.0); b.done()
    b.cut(10.5, reverse=True)
    # TP4056 USB-C 27.5x16.5: 18.5 x 28.5 x 6.2 pocket running to the +Z wall
    b.sketch(top); b.rect(*sk_top(0, 27.25), 18.5, 28.5); b.done()
    b.cut(6.2, reverse=True)
    # HX711 35x22: 36 x 23 x 4 pocket on the -Z side
    b.sketch(top); b.rect(*sk_top(0, -24.5), 36.0, 23.0); b.done()
    b.cut(4.0, reverse=True)
    # Wire channels battery <-> TP4056 / HX711, and ERM -> Part 4 LED-ring notch
    b.sketch(top)
    b.rect(*sk_top(0, 12.0), 4.0, 6.0)
    b.rect(*sk_top(0, -12.0), 4.0, 6.0)
    b.rect(*sk_top(-33.0, 7.5), 4.0, 11.0)
    b.done()
    b.cut(3.0, reverse=True)
    # 1027 coin ERM Ø10 x 2.7 press-fit pocket
    b.sketch(top); b.circle(*sk_top(-33.0, 17.0), 5.1); b.done()
    b.cut(2.8, reverse=True)
    # Tactile switch pocket behind the +X button port
    b.sketch(top); b.rect(*sk_top(35.0, 0), 8.0, 8.0); b.done()
    b.cut(12.0, reverse=True)

    # Underside: Qi coil pocket, non-slip ring groove, screw head recesses
    b.sketch("Top"); b.circle(0, 0, 24.5); b.done()
    b.cut(1.5)
    b.sketch("Top"); b.circle(0, 0, 40.5); b.circle(0, 0, 38.0); b.done()
    b.cut(1.2)
    b.sketch(top)
    for x, z in SCREWS:
        b.circle(*sk_top(x, z), 1.7)
    b.done()
    b.cut(H_BASE, reverse=True, through=True)
    b.sketch("Top")
    for x, z in SCREWS:
        b.circle(*sk_top(x, z), 3.25)
    b.done()
    b.cut(3.2)

    # USB-C window (+Z wall) and tare button port (+X wall)
    front_out = b.plane(46.0, ref="Front")
    b.sketch(front_out); b.rect(0.0, 11.0, 9.5, 4.0); b.done()
    b.cut(7.0, reverse=True)
    right_out = b.plane(46.0, ref="Right")
    b.sketch(right_out); b.circle(0.0, 7.0, 3.6); b.done()
    b.cut(8.0, reverse=True)

    b.save_part(name, ["ISOMETRIC", "TOP", "BOTTOM"], rgb=(0.50, 0.53, 0.58))


# ═══════════════════════════════════════════════════════════════════════════
# PART 4 — MID-CHASSIS (local Y = assembly Y - 14)
# ═══════════════════════════════════════════════════════════════════════════
def build_part4(b: Builder):
    name = f"{PREFIX}_Part4_MidChassis"
    print(f"\n=== {name} ===")
    b.t("solidworks_new_part")
    b.revolve([
        (0, 0), (35.0, 0),                    # Ø70 spigot (ring ID 71)
        (35.0, SPIGOT_H), (39.5, SPIGOT_H),
        (39.5, 24.0), (36.5, 24.0),
        (36.5, SPIGOT_H + 2.0), (33.0, SPIGOT_H + 2.0),
        (33.0, 2.0), (0, 2.0), (0, 0),
    ], 24.0)
    floor = b.plane(2.0)
    rim = b.plane(24.0)
    leg_top = b.plane(18.0)
    imu_top = b.plane(5.0)

    # Fixed-end pedestal under the M5 end (Z -34..-13, stops short of the flexure)
    b.sketch(floor); b.rect(*sk_top(0, -23.5), 16.0, 21.0); b.done()
    b.extrude(LC_BOTTOM_LOCAL - 2.0)
    # Inner M5 hole (Z -20) from below: Ø5.5 clearance + Ø10 x 5 head counterbore
    b.sketch("Top"); b.circle(*sk_top(0, -20.0), 2.75); b.done()
    b.cut(LC_BOTTOM_LOCAL)
    b.sketch("Top"); b.circle(*sk_top(0, -20.0), 5.0); b.done()
    b.cut(5.0)
    # Overload stop under the live end: 0.35 mm below the cell
    b.sketch(floor); b.rect(*sk_top(0, 26.0), 10.0, 12.0); b.done()
    b.extrude(LC_BOTTOM_LOCAL - 0.35 - 2.0)

    # Insert bosses for the 4 Part 5 screws; Ø4.2 x 6 pilots from below
    b.sketch(floor)
    for x, z in SCREWS:
        b.circle(*sk_top(x, z), 4.5)
    b.done()
    b.extrude(4.5)
    b.sketch("Top")
    for x, z in SCREWS:
        b.circle(*sk_top(x, z), 2.1)
    b.done()
    b.cut(6.0)

    # IMU boss + pins, ESP32 pocket (as v3)
    b.sketch(floor); b.rect(*sk_top(20.5, 0), 21.0, 16.0); b.done()
    b.extrude(3.0)
    b.sketch(imu_top)
    for x in (13.0, 28.0):
        b.circle(*sk_top(x, 5.5), 1.0)
    b.done()
    b.extrude(3.0)
    b.sketch(floor); b.rect(*sk_top(-19.0, -1.5), 18.5, 23.0); b.done()
    b.cut(1.0, reverse=True)

    # Wire holes down to the TP4056 / HX711 pockets, LED-ring notch in the spigot
    b.sketch("Top")
    b.circle(*sk_top(-11.0, 26.0), 4.0)
    b.circle(*sk_top(-13.0, -27.0), 4.0)
    b.done()
    b.cut(2.0)
    b.sketch("Top"); b.rect(*sk_top(-33.5, 0), 4.0, 5.0); b.done()
    b.cut(3.0)

    # Load cell through the wall: snug window for the fixed end (-Z) ...
    window_top = b.plane(LC_BOTTOM_LOCAL + LC_H + 0.1)
    b.sketch(window_top); b.rect(*sk_top(0, -37.25), 13.2, 7.5); b.done()
    b.cut(LC_H + 0.1)
    # ... and an open U-notch for the live end (+Z), widened toward +X for the 12° bayonet twist
    b.sketch(rim); b.rect(*sk_top(4.15, 37.0), 25.3, 10.0); b.done()
    b.cut(24.0 - (LC_BOTTOM_LOCAL - 1.0), reverse=True)

    # Bayonet: vertical entry slots at -12° / 168°, horizontal legs to the locked keys at 0° / 180°
    half_entry = math.degrees(2.0 / 39.5)
    half_key = math.degrees((1.5 + 1.0) / 39.5)
    b.sketch(rim)
    for base in (0.0, 180.0):
        b.poly(sector(37.9, 41.0, base - BAYONET_TWIST - half_entry, base - BAYONET_TWIST + half_entry))
    b.done()
    b.cut(12.0, reverse=True)
    b.sketch(leg_top)
    for base in (0.0, 180.0):
        b.poly(sector(37.9, 41.0, base - BAYONET_TWIST - half_entry, base + half_key))
    b.done()
    b.cut(6.0)

    b.save_part(name, ["ISOMETRIC", "TOP", "BOTTOM"], rgb=(0.78, 0.80, 0.84))


# ═══════════════════════════════════════════════════════════════════════════
# PART 1 — CRADLE (assembly coordinates)
# ═══════════════════════════════════════════════════════════════════════════
def build_part1(b: Builder):
    name = f"{PREFIX}_Part1_Cradle"
    print(f"\n=== {name} ===")
    b.t("solidworks_new_part")
    b.revolve([
        (0, F - 3.0), (40.5, F - 3.0),            # floor underside (1 mm above Part 4 rim)
        (40.5, 22.0), (43.0, 22.0),               # skirt, bottom 2.2 above the diffuser
        (43.0, F), (R_BAND, F),                   # shoulder = collar stop
        (R_BAND, F + BAND), (R_FINGER, F + BAND), # threaded band -> fingers
        (R_FINGER, Y_TIP - 0.5), (R_FINGER - 0.5, Y_TIP),
        (R_BORE, Y_TIP), (R_BORE, F), (0, F), (0, F - 3.0),
    ], Y_TIP)
    shoulder = b.plane(F)
    tip = b.plane(Y_TIP)
    under = b.plane(F - 3.0)
    boss_bottom = b.plane(Y_LC_TOP)
    key_top = b.plane(31.0)
    relief_top = b.plane(Y_LC_TOP + 1.3)

    # Male thread: RH, P3, 10 mm on the band, starting at the shoulder at +Z
    b.sketch(shoulder); b.circle(0, 0, R_BAND); b.done()
    helix = b.helix(b.latest_sketch_name(), BAND, PITCH)
    b.sketch("Right")
    b.poly([(-39.7, F - 1.32), (-41.1, F - 0.4), (-41.1, F + 0.4), (-39.7, F + 1.32)])
    b.done()
    print("   thread:", b.sweep(b.latest_sketch_name(), helix, cut=False))
    if len(b.doc.GetBodies2(0, True) or []) > 1:
        print("  ", b.t("solidworks_combine_bodies", {"operation": "ADD"}))

    # 12 slits x 1.6 mm, finger length 20
    b.sketch(tip)
    for a in SLIT_ANGLES:
        b.poly(radial_slot(a, 36.5, 41.5, 1.6))
    b.done()
    b.cut(FINGER, reverse=True)

    # Live-end boss over the M4 end (Z 14..39), down to the load-cell top
    b.sketch(under); b.rect(*sk_top(0, 26.5), 14.0, 25.0); b.done()
    b.extrude(F - 3.0 - Y_LC_TOP, reverse=True)
    b.sketch(boss_bottom)
    for z in (20.0, 35.0):
        b.circle(*sk_top(0, z), 2.25)          # M4 clearance
    b.done()
    b.cut(F - Y_LC_TOP)
    b.sketch(shoulder)
    for z in (20.0, 35.0):
        b.circle(*sk_top(0, z), 4.0)           # M4 SHCS head
    b.done()
    b.cut(4.2)

    # Bayonet keys (locked position 0° / 180°), Y 27..31
    b.sketch(key_top)
    for x in (39.5, -39.5):
        b.rect(x, 0, 2.0, 3.0)
    b.done()
    b.extrude(4.0, reverse=True)

    # Skirt relief channels for the load-cell ends, wide enough for the bayonet twist
    half_bar = math.degrees(7.35 / 40.5)
    b.sketch(relief_top)
    b.poly(sector(40.0, 41.5, -90.0 - half_bar, -90.0 + BAYONET_TWIST + half_bar))
    b.poly(sector(40.0, 41.5, 90.0 - half_bar, 90.0 + BAYONET_TWIST + half_bar))
    b.done()
    b.cut(Y_LC_TOP + 1.3 - 22.0)

    # Grip flutes, skipped over the relief channels
    b.sketch(shoulder)
    for i in range(18):
        a = i * 20.0
        if a in (80.0, 100.0, 260.0, 280.0):
            continue
        b.circle(43.0 * math.cos(math.radians(a)), 43.0 * math.sin(math.radians(a)), 1.0)
    b.done()
    b.cut(F - 22.0, reverse=True)

    b.save_part(name, ["ISOMETRIC", "FRONT", "BOTTOM"], rgb=(0.92, 0.92, 0.90))


# ═══════════════════════════════════════════════════════════════════════════
# PART 1C — TPU LINER (local bottom = tumbler floor)
# ═══════════════════════════════════════════════════════════════════════════
def build_part1c(b: Builder):
    name = f"{PREFIX}_Part1C_TPU_Liner"
    print(f"\n=== {name} ===")
    b.t("solidworks_new_part")
    h = Y_TIP - F
    b.revolve([(0, 0), (R_BORE, 0), (R_BORE, h), (R_BORE - 1.0, h), (R_BORE - 1.0, 1.0), (0, 1.0), (0, 0)], h)
    top = b.plane(h)
    b.sketch(top)
    for a in SLIT_ANGLES:
        b.poly(radial_slot(a, 36.5, 38.5, 1.6))
    b.done()
    b.cut(FINGER, reverse=True)
    b.save_part(name, ["ISOMETRIC", "FRONT"], rgb=(0.15, 0.15, 0.15))


# ═══════════════════════════════════════════════════════════════════════════
# PART 1B — CLAMP COLLAR (local bottom = shoulder + travel at first contact)
# ═══════════════════════════════════════════════════════════════════════════
def build_part1b(b: Builder):
    name = f"{PREFIX}_Part1B_ClampCollar"
    print(f"\n=== {name} ===")
    b.t("solidworks_new_part")
    # Cone line: radius at the finger-tip height = R_FINGER at first contact, -2.18 mm after 6 mm travel
    yc_tip = Y_TIP - Y_COLLAR                         # 24.0
    yc_top = yc_tip + 6.5
    r_top = R_FINGER - 0.02 - TAN_CONE * (yc_top - yc_tip)
    yc_cone = yc_tip - (R_COLLAR_BORE - (R_FINGER - 0.02)) / TAN_CONE
    # 1.6 mm lead-in counterbore at the thread major Ø: the groove only starts at the bottom face, so
    # without it the cradle tooth hits solid collar over the last quarter turn before the groove start.
    lead_in = 1.6
    b.revolve([(41.4, 0), (43.0, 0), (43.0, yc_top), (r_top, yc_top),
               (R_COLLAR_BORE, yc_cone), (R_COLLAR_BORE, lead_in), (41.4, lead_in), (41.4, 0)], yc_top)
    top = b.plane(yc_top)

    # Female thread: same start angle / pitch / hand as the cradle; seated 2 pitches up = in phase
    b.sketch("Top"); b.circle(0, 0, R_COLLAR_BORE); b.done()
    helix = b.helix(b.latest_sketch_name(), BAND, PITCH)
    # FDM clearance: ~0.45 mm per flank at the tooth crest (0.2 mm rubbed in the interference check,
    # because the swept tooth and groove deviate slightly). Radial engagement stays ~0.9 mm.
    b.sketch("Right")
    b.poly([(-39.9, -1.7), (-41.3, -0.85), (-41.3, 0.85), (-39.9, 1.7)])
    b.done()
    print("   thread:", b.sweep(b.latest_sketch_name(), helix, cut=True))

    # 18 grip flutes above the thread zone (keeps the 1.7 mm wall around the thread intact)
    b.sketch(top)
    for i in range(18):
        a = math.radians(i * 20.0)
        b.circle(43.0 * math.cos(a), 43.0 * math.sin(a), 1.0)
    b.done()
    b.cut(yc_top - BAND - 0.5, reverse=True)

    b.save_part(name, ["ISOMETRIC", "FRONT"], rgb=(0.30, 0.45, 0.65))


# ═══════════════════════════════════════════════════════════════════════════
# ASSEMBLY
# ═══════════════════════════════════════════════════════════════════════════
def build_assembly(b: Builder):
    comps = [
        (CAD_DIR / f"{PREFIX}_Part5_Baseplate.SLDPRT", 0, 0, 0, False),
        (COTS_DIR / "COTS_WS2812B_Ring_86x72.SLDPRT", 0, Y_LED, 0, True),
        (DIFFUSER, 0, Y_DIFF, 0, True),
        (CAD_DIR / f"{PREFIX}_Part4_MidChassis.SLDPRT", 0, Y_P4, 0, True),
        (COTS_DIR / "COTS_LoadCell_VLT-LCS002.SLDPRT", 0, Y_LC, 0, False),
        (CAD_DIR / f"{PREFIX}_Part1_Cradle.SLDPRT", 0, 0, 0, True),
        (CAD_DIR / f"{PREFIX}_Part1C_TPU_Liner.SLDPRT", 0, F, 0, True),
        (CAD_DIR / f"{PREFIX}_Part1B_ClampCollar.SLDPRT", 0, Y_COLLAR, 0, True),
        (COTS_DIR / "COTS_LiPo_TW102050.SLDPRT", 0, H_BASE - 10.5, 0, False),
        (COTS_DIR / "COTS_TP4056_Module.SLDPRT", 0, H_BASE - 6.2, 27.25, False),
        (COTS_DIR / "COTS_HX711_35x22.SLDPRT", 0, H_BASE - 4.0, -24.5, False),
        (COTS_DIR / "COTS_Qi_Receiver_Coil.SLDPRT", 0, 0.3, 0, False),
        (COTS_DIR / "COTS_ESP32_C3_SuperMini.SLDPRT", -19.0, Y_P4 + 1.0, -1.5, False),
        (COTS_DIR / "COTS_MPU6050_GY521_Box.SLDPRT", 20.5, Y_P4 + 5.0, 0, False),
        (COTS_DIR / "COTS_ERM_1027.SLDPRT", -33.0, H_BASE - 2.8, 17.0, False),
    ]
    assemble(b, f"{PREFIX}_Master_Assembly", comps)


STEPS = {"cots": build_cots, "part5": build_part5, "part4": build_part4, "part1": build_part1,
         "part1c": build_part1c, "part1b": build_part1b, "asm": build_assembly}


def main():
    wanted = [a.lower() for a in sys.argv[1:]] or list(STEPS)
    server = SolidWorksMCPServer()
    if not server.connection.connect():
        sys.exit("[!] SolidWorks connection failed")
    server.connection.app.Visible = True
    server.connection.app.CloseAllDocuments(True)
    b = Builder(server, EXPORTS_V4, INSP_V4)
    for step in wanted:
        STEPS[step](b)
    print("\nOutputs: mechanical/cad_models (SLDPRT/SLDASM), exports/v4 (STEP/STL), exports/v4/inspection (PNG)")


if __name__ == "__main__":
    main()
