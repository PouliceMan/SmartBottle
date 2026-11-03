"""
build_smartbottle_v4_2.py
=========================
SmartBottle v4.2: replaces the slotted 30 mm TPU liner with a TPU grip ring and a TPU floor tray.
Approved 2026-10-19 (PROJECT_STATE decision log, O30). Proposal: mechanical/proposals/tpu_liner_redesign.md.
v4.1 (`build_smartbottle_v4_1.py`) and v4.0 are imported and left untouched.

  CR-1  Part 1 cradle: grip-ring groove inside the finger tips (4 extra points in the base revolve profile):
        R38.0 -> R38.6 over Y 67.2..71.0. Flat bottom ledge at Y 67.2, straight root 3.2, 45 deg top flank 0.6,
        1.0 full-thickness land at the tip.
  CBORE Part 1 cradle: the M4 head counterbores D7.9 x 4.2 are cut DOWN into the floor (revolve cut about each screw axis, volume-checked). In v4.0
        and v4.1 that cut went UP (Y 42..46.2), so the heads stood 4 mm proud of the tumbler floor.
  O31   Part 1 cradle: M4 head passage. An ISO 4762 M4 head (dk 7.0) on the outer live-end screw (Z 35) reaches
        R38.5, past the R38 bore, so it cannot be lowered into its counterbore. A vertical scallop (circle
        R3.75 around the screw axis, i.e. 0.25 head clearance) is cut from the tip down to the counterbore.
  CR-2  Part 1C: TPU grip ring 1.6 x 3.0, ID 74.0, OD 77.2 (= groove root), 0.3 inner chamfers.
  CR-3  Part 1D: TPU floor tray, OD 75.8, 1.0 floor and wall, 5.0 tall, 0.5 inner fillet chamfer.
  CR-4  Assembly: liner removed, ring at Y 67.2, tray at Y 42.0. Interference check + `measure` (v4.1 routine).
  Test  TestRing_OD770/772/774 (TPU, Z-up) and TestCoupon_Groove (ASA, Z-up: 3 mm band + 12 fingers x 8 mm with
        the CR-1 groove). `m4check`: interference of the M4 head sweep envelope with the v4.1 and v4.2 cradles.
  Set   Unchanged parts (Part 5, Part 4, 1B collar, foot ring, insert coupon) are rebuilt with the v4.1/v4 functions
        under the v4.2 prefix; the v3.0 diffuser is re-exported into exports/v4.2.

Up axis: product parts are Y-up (assembly frame, as in v4.1). Test rings and the groove coupon are Z-up (bed = Z 0).

Usage:  python build_smartbottle_v4_2.py [part5] [part4] [part1] [part1c] [part1d] [part1b] [asm] [measure]
                                          [testrings] [coupon] [aids] [part2] [m4check]
        (no args = everything). Console output is appended to exports/v4.2/build_log.txt.
"""

import os
import sys
import json
import math
import datetime
import contextlib
from pathlib import Path

import pythoncom
import win32com.client

import build_smartbottle_v4 as v4
import build_smartbottle_v4_1 as v41
import build_print_aids_v4_1 as aids
from build_smartbottle_v3 import Builder, SolidWorksMCPServer, assemble, sk_top, P, CAD_DIR, COTS_DIR
from build_smartbottle_v4 import (radial_slot, sector, H_BASE, Y_LED, Y_DIFF, Y_P4, Y_LC_TOP, F, BAND, FINGER,
                                  Y_TIP, PITCH, Y_COLLAR, R_BORE, R_FINGER, R_BAND, SLIT_ANGLES, BAYONET_TWIST,
                                  DIFFUSER)
from build_smartbottle_v4_1 import (Tee, KEY_Y0, KEY_Y1, RELIEF_R, FLUTE_R, DRIP_BEVEL, HX_D, HX_Z)

PREFIX = "SmartBottle_v4.2"
EXPORTS = CAD_DIR / "exports" / "v4.2"
INSP = EXPORTS / "inspection"
LOG = EXPORTS / "build_log.txt"
TMP = Path(os.environ.get("TEMP", r"C:\Temp")) / "sbv42"

# -- CR-1 grip-ring groove in the finger bore (assembly Y, mm) -----------------------------------------------
R_RING_GROOVE = 38.6                 # groove root radius (0.6 deep into the 1.8 finger -> 1.2 left)
RING_LAND = 1.0                      # full-thickness finger tip above the groove
RING_CHAMFER = 0.6                   # 45 deg top flank (self-supporting in FDM)
RING_ROOT = 3.2                      # straight groove root = ring height 3.0 + 0.2 axial clearance
Y_GROOVE_TOP = Y_TIP - RING_LAND                                   # 71.0
Y_GROOVE_ROOT_TOP = Y_GROOVE_TOP - RING_CHAMFER                    # 70.4
Y_GROOVE_LEDGE = Y_GROOVE_ROOT_TOP - RING_ROOT                     # 67.2

# -- O31 M4 head passage ----------------------------------------------------------------------------------
M4_Z = (20.0, 35.0)                  # live-end screw positions (model Z) - from the load-cell listing (assumed)
M4_HEAD_D = 7.0                      # ISO 4762 M4 head diameter, max
M4_HEAD_K = 4.0                      # ISO 4762 M4 head height, max
M4_CBORE_D = 7.9                     # head counterbore (v4: 8.0; 7.9 so it is not tangent to the boss end face at Z 39, which made the revolve cut fail)
M4_CBORE_DEPTH = 4.2                 # counterbore below the tumbler floor (v4): head 0.2 below the floor
M4_HEAD_CLEAR = 0.25                 # radial clearance of the head in the passage
R_M4_PASSAGE = M4_HEAD_D / 2 + M4_HEAD_CLEAR                        # 3.75

# -- CR-2 Part 1C grip ring (part-local, bottom face = 0) ---------------------------------------------------
RING_OD = 77.2                       # single parameter: CAD nominal (test variants 77.0 / 77.2 / 77.4)
R_RING_IN = 37.0                     # ID 74.0 = old liner ID (grip range ~70.3..73.6, proposal 4.1)
H_RING = 3.0
C_RING_IN = 0.3                      # 45 deg chamfers on both inner edges (tumbler lead-in, symmetric part)
TEST_RING_ODS = (77.0, 77.2, 77.4)

# -- CR-3 Part 1D floor tray (part-local, bottom face = 0) ---------------------------------------------------
R_TRAY_OUT = 37.9                    # OD 75.8 in the D76 bore (0.1 radial clearance nominal)
T_TRAY_WALL = 1.0
T_TRAY_FLOOR = 1.0                   # tumbler still stands at Y 43.0
H_TRAY = 5.0
C_TRAY_FIL = 0.5                     # inner floor/rim 45 deg fillet chamfer

# -- Part 5F foot ring, O32 (2026-10-19): grip fit on the groove's inner wall (R38.0), glue only as a fallback ----------
FOOT_RING_GRIP = 0.05                # radial interference on the ID (diameter -0.1); outer clearance 0.15 and 0.4 proud kept

# -- Groove coupon (ASA, Z-up) -----------------------------------------------------------------------------
CPN_BAND = 3.0
CPN_FINGER = 8.0


def ring_profile(od=RING_OD):
    ro, ri, c = od / 2.0, R_RING_IN, C_RING_IN
    return [(ri + c, 0.0), (ro, 0.0), (ro, H_RING), (ri + c, H_RING), (ri, H_RING - c), (ri, c), (ri + c, 0.0)]


def tray_profile():
    ri = R_TRAY_OUT - T_TRAY_WALL
    return [(0.0, 0.0), (R_TRAY_OUT, 0.0), (R_TRAY_OUT, H_TRAY), (ri, H_TRAY), (ri, T_TRAY_FLOOR + C_TRAY_FIL),
            (ri - C_TRAY_FIL, T_TRAY_FLOOR), (0.0, T_TRAY_FLOOR), (0.0, 0.0)]


def finger_groove_points(y_tip):
    """Bore profile points from the finger tip down to the groove ledge (radius, height)."""
    yt = y_tip - RING_LAND
    return [(R_BORE, y_tip), (R_BORE, yt), (R_RING_GROOVE, yt - RING_CHAMFER),
            (R_RING_GROOVE, yt - RING_CHAMFER - RING_ROOT), (R_BORE, yt - RING_CHAMFER - RING_ROOT)]


def _volume(b: Builder):
    mp = json.loads(b.t("solidworks_get_mass_properties"))
    return float(mp.get("volume_mm3") or mp.get("volume"))


def cut_checked(b: Builder, draw, depth, min_removed, max_removed, reverse=False):
    """Cut-extrude `draw()`'s sketch and verify the removed volume. If it is outside [min, max] (wrong
    direction), delete the cut with its sketch and redo it in the other direction."""
    for attempt, rev in enumerate((reverse, not reverse)):
        v0 = _volume(b)
        draw()
        name = b.cut(depth, reverse=rev)
        removed = v0 - _volume(b)
        ok = min_removed <= removed <= max_removed
        print(f"   [cut-check] {name} reverse={rev}: removed {removed:.1f} mm3 "
              f"(expected {min_removed:.1f}..{max_removed:.1f}) -> {'OK' if ok else 'WRONG, redo'}")
        if ok:
            return name
        doc = b.doc
        doc.ClearSelection2(True)
        doc.FeatureByName(name).Select2(False, 0)
        doc.Extension.DeleteSelection2(1)         # swDelete_Absorbed: the cut and its sketch
        doc.ForceRebuild3(False)
    raise RuntimeError("cut_checked: neither direction removed the expected volume")


def revolve_zup(b: Builder, profile_rz, h):
    """Revolve about the model Z axis (bed normal) so the part is natively Z-up.
    Top-type sketch mapping (x, y) -> (X, -Z): a point at radius r and height z is sketch (r, -z)."""
    b.sketch("Top")
    b.t("solidworks_sketch_centerline", {"x1": 0.0, "y1": 5.0, "x2": 0.0, "y2": -(h + 5.0)})
    b.poly([(r, -z) for r, z in profile_rz], close=False)
    b.done()
    b.t("solidworks_revolve", {"angle": 360.0})


@contextlib.contextmanager
def prefixed():
    """Run v4 / v4.1 / print-aid builders under the v4.2 prefix and export folder."""
    saved = (v4.PREFIX, v41.PREFIX, aids.PREFIX, aids.EXPORTS)
    v4.PREFIX = v41.PREFIX = aids.PREFIX = PREFIX
    aids.EXPORTS = EXPORTS
    try:
        yield
    finally:
        v4.PREFIX, v41.PREFIX, aids.PREFIX, aids.EXPORTS = saved


# =============================================================================================================
# PART 1 - CRADLE (assembly coordinates): v4.1 + CR-1 groove + O31 M4 head passage
# =============================================================================================================
def build_part1(b: Builder):
    name = f"{PREFIX}_Part1_Cradle"
    print(f"\n=== {name} ===")
    print(f"   CR-1 groove R{R_BORE}->R{R_RING_GROOVE} at Y {Y_GROOVE_LEDGE:.1f}..{Y_GROOVE_TOP:.1f} "
          f"(root {RING_ROOT}, 45 deg flank {RING_CHAMFER}, tip land {RING_LAND})")
    b.t("solidworks_new_part")
    b.revolve([
        (0, F - 3.0), (40.5, F - 3.0),            # floor underside (1 mm above Part 4 rim)
        (40.5, 22.0 + DRIP_BEVEL),                # skirt inner face
        (40.5 + DRIP_BEVEL, 22.0), (43.0, 22.0),  # O17 drip edge
        (43.0, F), (R_BAND, F),                   # shoulder = collar stop
        (R_BAND, F + BAND), (R_FINGER, F + BAND), # threaded band -> fingers
        (R_FINGER, Y_TIP - 0.5), (R_FINGER - 0.5, Y_TIP),
        *finger_groove_points(Y_TIP),             # CR-1 grip-ring groove
        (R_BORE, F), (0, F), (0, F - 3.0),
    ], Y_TIP)
    shoulder = b.plane(F)
    tip = b.plane(Y_TIP)
    under = b.plane(F - 3.0)
    boss_bottom = b.plane(Y_LC_TOP)
    key_top = b.plane(KEY_Y1)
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

    # 12 slits x 1.6 mm, finger length 20 (they also cut through the groove)
    b.sketch(tip)
    for a in SLIT_ANGLES:
        b.poly(radial_slot(a, 36.5, 41.5, 1.6))
    b.done()
    b.cut(FINGER, reverse=True)

    # Live-end boss over the M4 end, down to the load-cell top
    b.sketch(under); b.rect(*sk_top(0, 26.5), 14.0, 25.0); b.done()
    b.extrude(F - 3.0 - Y_LC_TOP, reverse=True)
    b.sketch(boss_bottom)
    for z in M4_Z:
        b.circle(*sk_top(0, z), 2.25)          # M4 clearance
    b.done()
    b.cut(F - Y_LC_TOP)
    # M4 SHCS head counterbores D7.9 x 4.2 DOWN from the tumbler floor. In v4.0/v4.1 the extrude-cut went UP
    # (Y 42..46.2, found 2026-10-19 from STL sections), so the heads had no recess. FeatureCut4 on this plane
    # cuts up in both Dir settings (verified: 16.0 mm3 removed either way), so each counterbore is a revolve
    # cut about its own screw axis (Right-type sketch: (x, y) -> (-Z, Y)), which has no direction ambiguity.
    for z in M4_Z:
        v0 = _volume(b)
        y0 = F - M4_CBORE_DEPTH
        b.sketch("Right")
        b.t("solidworks_sketch_centerline", {"x1": -z, "y1": y0 - 1.0, "x2": -z, "y2": F + 1.0})
        r = M4_CBORE_D / 2
        b.poly([(-z, y0), (-z - r, y0), (-z - r, F), (-z, F)])
        b.done()
        b.t("solidworks_cut_revolve", {"angle": 360.0})
        removed = v0 - _volume(b)
        expect = math.pi * (r ** 2 - 2.25 ** 2) * M4_CBORE_DEPTH
        print(f"   [cut-check] counterbore Z {z}: removed {removed:.1f} mm3 (expected ~{expect:.1f}, "
              f"Y {y0:.1f}..{F:.1f})")
        if not 0.9 * expect <= removed <= 1.15 * expect:
            raise RuntimeError("counterbore revolve cut removed an unexpected volume")

    # O31: head passage for every screw whose head would not clear the bore (only Z 35 here)
    need = [z for z in M4_Z if z + M4_HEAD_D / 2 > R_BORE - 1e-9]
    print(f"   O31 head passage (R{R_M4_PASSAGE} around the screw axis, tip -> counterbore) for Z = {need}")
    if need:
        b.sketch(tip)
        for z in need:
            b.circle(*sk_top(0, z), R_M4_PASSAGE)
        b.done()
        b.cut(Y_TIP - F)                       # down from the tip plane to the tumbler floor (counterbore top)

    # Bayonet keys (locked position 0 / 180 deg), Y 27..31
    b.sketch(key_top)
    for x in (39.5, -39.5):
        b.rect(x, 0, 2.0, 3.0)
    b.done()
    b.extrude(KEY_Y1 - KEY_Y0, reverse=True)

    # Skirt relief channels for the load-cell ends, wide enough for the bayonet twist
    half_bar = math.degrees(7.35 / 40.5)
    b.sketch(relief_top)
    b.poly(sector(40.0, RELIEF_R, -90.0 - half_bar, -90.0 + BAYONET_TWIST + half_bar))
    b.poly(sector(40.0, RELIEF_R, 90.0 - half_bar, 90.0 + BAYONET_TWIST + half_bar))
    b.done()
    b.cut(Y_LC_TOP + 1.3 - 22.0)

    # Grip flutes, skipped over the relief channels
    b.sketch(shoulder)
    for i in range(18):
        a = i * 20.0
        if a in (80.0, 100.0, 260.0, 280.0):
            continue
        b.circle(FLUTE_R * math.cos(math.radians(a)), FLUTE_R * math.sin(math.radians(a)), 1.0)
    b.done()
    b.cut(F - 22.0, reverse=True)

    b.save_part(name, ["ISOMETRIC", "FRONT", "BOTTOM"], rgb=(0.92, 0.92, 0.90))


# =============================================================================================================
# PART 1C - TPU GRIP RING, PART 1D - TPU FLOOR TRAY (Y-up, local bottom = 0)
# =============================================================================================================
def build_part1c(b: Builder):
    name = f"{PREFIX}_Part1C_GripRing"
    print(f"\n=== {name} ===  ID {2 * R_RING_IN:.1f}  OD {RING_OD:.1f}  H {H_RING}")
    b.t("solidworks_new_part")
    b.revolve(ring_profile(), H_RING)
    b.save_part(name, ["ISOMETRIC", "FRONT"], rgb=(0.15, 0.15, 0.15))


def build_part1d(b: Builder):
    name = f"{PREFIX}_Part1D_FloorTray"
    print(f"\n=== {name} ===  OD {2 * R_TRAY_OUT:.1f}  wall {T_TRAY_WALL}  floor {T_TRAY_FLOOR}  H {H_TRAY}")
    b.t("solidworks_new_part")
    b.revolve(tray_profile(), H_TRAY)
    b.save_part(name, ["ISOMETRIC", "FRONT"], rgb=(0.15, 0.15, 0.15))


# =============================================================================================================
# TEST PARTS (Z-up): ring OD variants, ASA groove coupon
# =============================================================================================================
def build_testrings(b: Builder):
    for od in TEST_RING_ODS:
        name = f"{PREFIX}_TestRing_OD{int(round(od * 10))}"
        print(f"\n=== {name} ===  (Z-up)")
        b.t("solidworks_new_part")
        revolve_zup(b, ring_profile(od), H_RING)
        b.save_part(name, ["ISOMETRIC"], rgb=(0.15, 0.15, 0.15))


def build_coupon(b: Builder):
    name = f"{PREFIX}_TestCoupon_Groove"
    zt = CPN_BAND + CPN_FINGER
    print(f"\n=== {name} ===  (Z-up) band {CPN_BAND} + 12 fingers x {CPN_FINGER}, groove as CR-1")
    b.t("solidworks_new_part")
    prof = [(R_BORE, 0.0), (R_FINGER, 0.0), (R_FINGER, zt - 0.5), (R_FINGER - 0.5, zt),
            *finger_groove_points(zt), (R_BORE, 0.0)]
    revolve_zup(b, prof, zt)
    b.report("coupon revolve")
    top = b.plane(zt, ref="Front")            # Front-type plane: sketch (x, y) -> (X, Y)
    b.sketch(top)
    for a in SLIT_ANGLES:
        b.poly(radial_slot(a, 36.5, 41.5, 1.6))
    b.done()
    b.cut(CPN_FINGER)                          # starts at the top face: auto-flips into the part if needed
    b.save_part(name, ["ISOMETRIC", "TOP"], rgb=(0.92, 0.92, 0.90))


# =============================================================================================================
# Unchanged parts under the v4.2 prefix
# =============================================================================================================
def build_part5(b):
    with prefixed():
        v41.build_part5(b)


def build_part4(b):
    with prefixed():
        v41.build_part4(b)


def build_part1b(b):
    with prefixed():
        v4.build_part1b(b)


def build_aids(b):
    with prefixed():
        aids.build_coupon(b)
    build_footring(b)


def build_footring(b):
    """O32: foot ring grips the groove's inner wall by hoop tension (ID 0.1 undersize)."""
    saved = aids.RING_RI
    aids.RING_RI = aids.GROOVE_RI - FOOT_RING_GRIP                   # 37.95
    print(f"\n   O32 foot ring: R{aids.RING_RI:.2f}..R{aids.RING_RO:.2f} x {aids.RING_H:.2f}: ID {2 * aids.RING_RI:.2f} on the "
          f"D{2 * aids.GROOVE_RI:.1f} groove wall = {FOOT_RING_GRIP} radial grip; OD {2 * aids.RING_RO:.2f} in D{2 * aids.GROOVE_RO:.1f} "
          f"= {aids.GROOVE_RO - aids.RING_RO:.2f} radial clearance; {aids.RING_PROUD} proud")
    try:
        with prefixed():
            aids.build_footring(b)
    finally:
        aids.RING_RI = saved


def export_part2(b):
    with prefixed():
        aids.export_part2(b)


# =============================================================================================================
# ASSEMBLY (CR-4) and MEASURE
# =============================================================================================================
def build_assembly(b: Builder):
    comps = [
        (CAD_DIR / f"{PREFIX}_Part5_Baseplate.SLDPRT", 0, 0, 0, False),
        (COTS_DIR / "COTS_WS2812B_Ring_86x72.SLDPRT", 0, Y_LED, 0, True),
        (DIFFUSER, 0, Y_DIFF, 0, True),
        (CAD_DIR / f"{PREFIX}_Part4_MidChassis.SLDPRT", 0, Y_P4, 0, True),
        (COTS_DIR / "COTS_LoadCell_VLT-LCS002.SLDPRT", 0, v4.Y_LC, 0, False),
        (CAD_DIR / f"{PREFIX}_Part1_Cradle.SLDPRT", 0, 0, 0, True),
        (CAD_DIR / f"{PREFIX}_Part1D_FloorTray.SLDPRT", 0, F, 0, True),
        (CAD_DIR / f"{PREFIX}_Part1C_GripRing.SLDPRT", 0, Y_GROOVE_LEDGE, 0, True),
        (CAD_DIR / f"{PREFIX}_Part1B_ClampCollar.SLDPRT", 0, Y_COLLAR, 0, True),
        (COTS_DIR / "COTS_LiPo_TW102050.SLDPRT", 0, H_BASE - 10.5, 0, False),
        (COTS_DIR / "COTS_TP4056_Module.SLDPRT", 0, H_BASE - 6.2, 27.25, False),
        (COTS_DIR / "COTS_HX711_35x22.SLDPRT", 0, H_BASE - HX_D, HX_Z, False),
        (COTS_DIR / "COTS_Qi_Receiver_Coil.SLDPRT", 0, 0.3, 0, False),
        (COTS_DIR / "COTS_ESP32_C3_SuperMini.SLDPRT", -19.0, Y_P4 + 1.0, -1.5, False),
        (COTS_DIR / "COTS_MPU6050_GY521_Box.SLDPRT", 20.5, Y_P4 + 5.0, 0, False),
    ]
    assemble(b, f"{PREFIX}_Master_Assembly", comps)


def measure(b: Builder):
    with prefixed():
        v41.measure(b)
    print(f"   grip ring: ledge Y {Y_GROOVE_LEDGE:.1f}, ring top Y {Y_GROOVE_LEDGE + H_RING:.1f}, "
          f"axial clearance to the flank {RING_ROOT - H_RING:.1f}; ring ID {2 * R_RING_IN:.1f} vs finger bore "
          f"{2 * R_BORE:.1f} -> protrudes {R_BORE - R_RING_IN:.1f}; ring OD {RING_OD:.1f} vs groove root "
          f"{2 * R_RING_GROOVE:.1f} -> diametral {RING_OD - 2 * R_RING_GROOVE:+.2f}")
    print(f"   floor tray: OD {2 * R_TRAY_OUT:.1f} vs bore {2 * R_BORE:.1f} -> radial clearance "
          f"{R_BORE - R_TRAY_OUT:.2f}; tumbler stands at Y {F + T_TRAY_FLOOR:.1f}")


# =============================================================================================================
# O31 - M4 head insertion check: interference of the head sweep envelope with the cradle
# =============================================================================================================
def _insert_at_origin(b, asm, path):
    """Insert a part with its ORIGIN at the assembly origin (AddComponent5 places the bbox centre)."""
    def ins(x, y, z):
        before = {c.Name2 for c in (asm.GetComponents(True) or [])}
        b.t("solidworks_insert_component", {"path": str(path), "x": x, "y": y, "z": z})
        comp = next(c for c in asm.GetComponents(True) if c.Name2 not in before)
        o = comp.Transform2.ArrayData
        return comp, (o[9] * 1000.0, o[10] * 1000.0, o[11] * 1000.0)
    comp, (ox, oy, oz) = ins(0.0, 0.0, 0.0)
    if max(abs(ox), abs(oy), abs(oz)) > 0.001:
        asm.ClearSelection2(True)
        comp.Select4(False, win32com.client.VARIANT(pythoncom.VT_DISPATCH, None), False)
        P(asm, "EditDelete")
        comp, (ox, oy, oz) = ins(-ox, -oy, -oz)
    asm.ClearSelection2(True)
    comp.Select4(False, win32com.client.VARIANT(pythoncom.VT_DISPATCH, None), False)
    P(asm, "FixComponent")
    return comp, (ox, oy, oz)


def m4check(b: Builder):
    """Head envelopes (D7.0 x full travel) per screw: 'pass' = Y 42 (floor) .. 80 (above the tips), 'seat' =
    the seated head Y 37.8..41.8. Each is a separate part so the interference list names the failing one."""
    TMP.mkdir(parents=True, exist_ok=True)
    y_seat = F - M4_CBORE_DEPTH                                 # head underside when seated: Y 37.8
    print(f"\n=== O31 M4 head check ===  head D{M4_HEAD_D} x {M4_HEAD_K} (ISO 4762 max) at Z {M4_Z}")
    for z in M4_Z:
        print(f"   Z {z}: head outer radius {z + M4_HEAD_D / 2:.2f} vs finger bore R{R_BORE} -> "
              f"{'CLEAR' if z + M4_HEAD_D / 2 <= R_BORE else 'BLOCKED by %.2f' % (z + M4_HEAD_D / 2 - R_BORE)}")
    envelopes = []
    for kind, y0, h in (("pass", F, Y_TIP + 8.0 - F), ("seat", y_seat, M4_HEAD_K)):
        for z in M4_Z:
            path = TMP / f"M4Head_{kind}_Z{int(z)}.SLDPRT"
            b.t("solidworks_new_part")
            pl = b.plane(y0)
            b.sketch(pl); b.circle(*sk_top(0, z), M4_HEAD_D / 2); b.done()
            b.extrude(h)                                        # Top-type: reverse=False = up (checked below)
            box = [v * 1000.0 for v in b.doc.GetBodies2(0, True)[0].GetBodyBox()]
            if abs(box[1] - y0) > 0.01:
                raise RuntimeError(f"head envelope went the wrong way: Y {box[1]:.2f}..{box[4]:.2f}")
            print(f"   envelope {path.stem}: Y {box[1]:.1f}..{box[4]:.1f}")
            if path.exists():
                path.unlink()
            b.t("solidworks_save_document", {"path": str(path)})
            b.t("solidworks_close_document")
            envelopes.append(path)
    for label, cradle in (("v4.1", CAD_DIR / "SmartBottle_v4.1_Part1_Cradle.SLDPRT"),
                          ("v4.2", CAD_DIR / f"{PREFIX}_Part1_Cradle.SLDPRT")):
        b.t("solidworks_new_assembly")
        asm = b.doc
        _, o1 = _insert_at_origin(b, asm, cradle)
        for env in envelopes:
            _insert_at_origin(b, asm, env)
        print(f"   {label} cradle origin {tuple(round(v, 3) for v in o1)}")
        print(f"   {label} cradle vs head envelopes:", b.t("solidworks_check_interference"))
        b.app.CloseDoc(P(asm, "GetTitle"))


STEPS = {"part5": build_part5, "part4": build_part4, "part1": build_part1, "part1c": build_part1c,
         "part1d": build_part1d, "part1b": build_part1b, "asm": build_assembly, "measure": measure,
         "testrings": build_testrings, "coupon": build_coupon, "aids": build_aids, "footring": build_footring, "part2": export_part2,
         "m4check": m4check}


def main():
    wanted = [a.lower() for a in sys.argv[1:]] or list(STEPS)
    EXPORTS.mkdir(parents=True, exist_ok=True)
    log = open(LOG, "a", encoding="utf-8")
    sys.stdout = Tee(sys.__stdout__, log)
    print(f"\n##### {PREFIX} build {datetime.datetime.now():%Y-%m-%d %H:%M} steps={wanted}")
    try:
        server = SolidWorksMCPServer()
        if not server.connection.connect():
            sys.exit("[!] SolidWorks connection failed")
        server.connection.app.Visible = True
        server.connection.app.CloseAllDocuments(True)
        b = Builder(server, EXPORTS, INSP)
        for step in wanted:
            STEPS[step](b)
        print("\nOutputs: mechanical/cad_models (SLDPRT/SLDASM), exports/v4.2 (STEP/STL), exports/v4.2/inspection (PNG)")
    finally:
        sys.stdout = sys.__stdout__
        log.close()


if __name__ == "__main__":
    main()
