"""
build_smartbottle_v4_1.py
=========================
SmartBottle v4.1 â€” a parameter/feature revision of v4.0 (`build_smartbottle_v4.py`, left untouched).
Decisions behind each change: docs/PROJECT_STATE.md Â§3 (2026-10-17) and mechanical/v4_design_review.md Â§9.

  N1   Lift-off (bayonet) gap 1.0 -> 0.4 mm: Part 4 keyway leg ceiling lowered (KEY_GAP_UP).
  ERM  dropped: Part 5 ERM pocket and its wire channel removed; ERM left out of the assembly. (No LDR window
       existed in v4, so nothing to remove for the LDR.)
  N2   Thin sections fixed without moving any electronics interface:
         - Part 5/Part 4 M3 screws moved 0.7 mm outward in X (21.6, Â±20.9): M3 hole <-> HX711 pocket 1.2 -> 1.9
         - Part 5 switch pocket 12 -> 11.2 deep: floor over the non-slip groove 0.8 -> 1.6
         - Cradle relief channels to R41.4 (was 41.5), flute centres to R43.4: skirt 1.5 -> 1.6 / 1.9
         - Part 4 flange underside: 4.5 mm flat ledge -> 1.8 mm land (0.8 mm diffuser contact) + 45Â° chamfer
  O2   HX711 pocket 36 x 23 x 4 on the -Z side of Part 5 kept as proposed (status `assumed`).
  O17  Drip edge: 45Â° x 1.5 inner bevel on the skirt bottom, so the outer 1 mm land is the lowest edge.

Part 1B (collar), Part 1C (liner), Part 2 (diffuser) and the COTS models are geometrically unchanged; 1B and
1C are rebuilt from the v4 functions under the v4.1 file prefix so the v4.1 set is complete.

Usage:  python build_smartbottle_v4_1.py [part5] [part4] [part1] [part1c] [part1b] [asm] [measure]
        (no args = everything). Each run appends its console output to exports/v4.1/build_log.txt.
"""

import sys
import math
import datetime
import contextlib

import build_smartbottle_v4 as v4
from build_smartbottle_v3 import Builder, SolidWorksMCPServer, assemble, sk_top, P, CAD_DIR, COTS_DIR
from build_smartbottle_v4 import (sector, radial_slot, H_BASE, Y_LED, Y_DIFF, Y_P4, SPIGOT_H,
                                  LC_BOTTOM_LOCAL, Y_LC, LC_H, Y_LC_TOP, F, BAND, FINGER, Y_TIP, PITCH,
                                  Y_COLLAR, R_BORE, R_FINGER, R_BAND, SLIT_ANGLES, BAYONET_TWIST, DIFFUSER)

PREFIX = "SmartBottle_v4.1"
EXPORTS = CAD_DIR / "exports" / "v4.1"
INSP = EXPORTS / "inspection"
LOG = EXPORTS / "build_log.txt"

# â”€â”€ v4.1 parameters (mm) â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
# N1 bayonet: cradle keys span assembly Y 27..31; keyway leg = key Â± gaps
KEY_Y0, KEY_Y1 = 27.0, 31.0
KEY_GAP_UP = 0.4                    # lift-off stop (decided 2026-10-17), was 1.0
KEY_GAP_DOWN = 1.0                  # must stay > OVERLOAD_GAP so the keys never become the down stop
OVERLOAD_GAP = 0.35                 # live end -> Part 4 overload stop (unchanged)
# N2 Part 5 / Part 4 screws: X moved 20.9 -> 21.6 (PCD 59.1 -> 60.1)
SCREW_X, SCREW_Z = 21.6, 20.9
SCREWS = [(SCREW_X, SCREW_Z), (-SCREW_X, SCREW_Z), (-SCREW_X, -SCREW_Z), (SCREW_X, -SCREW_Z)]
SWITCH_DEPTH = 11.2                 # was 12.0 -> 1.6 floor over the 1.2 groove (port Ã˜7.2 at Y 7 still clear)
# N2 cradle skirt (R40.5..43)
RELIEF_R = 41.4                     # was 41.5: skirt 1.6 at the relief, bar-corner gap 0.9 (corner radius 40.5)
FLUTE_R = 43.4                      # was 43.0: flute Ã˜2 cuts to R42.4 -> skirt 1.9 at the flutes
# N2 Part 4 flange: diffuser bore is R36, so keep a short land and chamfer the rest at 45Â°
FLANGE_LAND = 1.8                   # R35 -> R36.8 flat (0.8 mm bears on the diffuser), then 45Â° to R39.5
# O17 drip edge on the skirt bottom
DRIP_BEVEL = 1.5                    # 45Â° inner bevel; outer flat land 43 - 40.5 - 1.5 = 1.0
# O2 HX711 pocket (assumed envelope 35 x 22 x <=4 incl. wiring; measure on arrival)
HX_W, HX_L, HX_D, HX_Z = 36.0, 23.0, 4.0, -24.5


class Tee:
    """Mirror stdout into the build log so the interference result is kept with the outputs."""
    def __init__(self, *streams):
        self.streams = streams

    def write(self, s):
        for st in self.streams:
            st.write(s)

    def flush(self):
        for st in self.streams:
            st.flush()


# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
# PART 5 â€” BASEPLATE (OD 86, H 14)
# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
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
    # HX711 (assumed 35x22): 36 x 23 x 4 pocket on the -Z side, near the load-cell fixed end
    b.sketch(top); b.rect(*sk_top(0, HX_Z), HX_W, HX_L); b.done()
    b.cut(HX_D, reverse=True)
    # Wire channels battery <-> TP4056 / HX711 (the ERM channel is gone)
    b.sketch(top)
    b.rect(*sk_top(0, 12.0), 4.0, 6.0)
    b.rect(*sk_top(0, -12.0), 4.0, 6.0)
    b.done()
    b.cut(3.0, reverse=True)
    # Tactile switch pocket behind the +X button port
    b.sketch(top); b.rect(*sk_top(35.0, 0), 8.0, 8.0); b.done()
    b.cut(SWITCH_DEPTH, reverse=True)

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


# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
# PART 4 â€” MID-CHASSIS (local Y = assembly Y - 14)
# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
def build_part4(b: Builder):
    name = f"{PREFIX}_Part4_MidChassis"
    print(f"\n=== {name} ===")
    b.t("solidworks_new_part")
    land_r = 35.0 + FLANGE_LAND
    b.revolve([
        (0, 0), (35.0, 0),                    # Ã˜70 spigot (ring ID 71)
        (35.0, SPIGOT_H), (land_r, SPIGOT_H),  # short land clamps the diffuser (R36..36.8)
        (39.5, SPIGOT_H + 39.5 - land_r),     # 45Â° chamfer instead of a 4.5 mm flat overhang
        (39.5, 24.0), (36.5, 24.0),
        (36.5, SPIGOT_H + 2.0), (33.0, SPIGOT_H + 2.0),
        (33.0, 2.0), (0, 2.0), (0, 0),
    ], 24.0)
    floor = b.plane(2.0)
    rim = b.plane(24.0)
    leg_top = b.plane(KEY_Y1 + KEY_GAP_UP - Y_P4)          # 17.4 local
    imu_top = b.plane(5.0)

    # Fixed-end pedestal under the M5 end (Z -34..-13, stops short of the flexure)
    b.sketch(floor); b.rect(*sk_top(0, -23.5), 16.0, 21.0); b.done()
    b.extrude(LC_BOTTOM_LOCAL - 2.0)
    # Inner M5 hole (Z -20) from below: Ã˜5.5 clearance + Ã˜10 x 5 head counterbore
    b.sketch("Top"); b.circle(*sk_top(0, -20.0), 2.75); b.done()
    b.cut(LC_BOTTOM_LOCAL)
    b.sketch("Top"); b.circle(*sk_top(0, -20.0), 5.0); b.done()
    b.cut(5.0)
    # Overload stop under the live end
    b.sketch(floor); b.rect(*sk_top(0, 26.0), 10.0, 12.0); b.done()
    b.extrude(LC_BOTTOM_LOCAL - OVERLOAD_GAP - 2.0)

    # Insert bosses for the 4 Part 5 screws; Ã˜4.2 x 6 pilots from below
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

    # IMU boss + pins, ESP32 pocket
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
    # ... and an open U-notch for the live end (+Z), widened toward +X for the 12Â° bayonet twist
    b.sketch(rim); b.rect(*sk_top(4.15, 37.0), 25.3, 10.0); b.done()
    b.cut(24.0 - (LC_BOTTOM_LOCAL - 1.0), reverse=True)

    # Bayonet: vertical entry slots at -12Â° / 168Â°, horizontal legs to the locked keys at 0Â° / 180Â°.
    # Leg spans assembly Y (KEY_Y0 - KEY_GAP_DOWN) .. (KEY_Y1 + KEY_GAP_UP) = 26.0 .. 31.4
    half_entry = math.degrees(2.0 / 39.5)
    half_key = math.degrees((1.5 + 1.0) / 39.5)
    b.sketch(rim)
    for base in (0.0, 180.0):
        b.poly(sector(37.9, 41.0, base - BAYONET_TWIST - half_entry, base - BAYONET_TWIST + half_entry))
    b.done()
    b.cut(24.0 - (KEY_Y0 - KEY_GAP_DOWN - Y_P4), reverse=True)
    b.sketch(leg_top)
    for base in (0.0, 180.0):
        b.poly(sector(37.9, 41.0, base - BAYONET_TWIST - half_entry, base + half_key))
    b.done()
    b.cut((KEY_Y1 + KEY_GAP_UP) - (KEY_Y0 - KEY_GAP_DOWN))

    b.save_part(name, ["ISOMETRIC", "TOP", "BOTTOM"], rgb=(0.78, 0.80, 0.84))


# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
# PART 1 â€” CRADLE (assembly coordinates)
# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
def build_part1(b: Builder):
    name = f"{PREFIX}_Part1_Cradle"
    print(f"\n=== {name} ===")
    b.t("solidworks_new_part")
    b.revolve([
        (0, F - 3.0), (40.5, F - 3.0),            # floor underside (1 mm above Part 4 rim)
        (40.5, 22.0 + DRIP_BEVEL),                # skirt inner face
        (40.5 + DRIP_BEVEL, 22.0), (43.0, 22.0),  # O17 drip edge: 45Â° inner bevel, outer land lowest
        (43.0, F), (R_BAND, F),                   # shoulder = collar stop
        (R_BAND, F + BAND), (R_FINGER, F + BAND), # threaded band -> fingers
        (R_FINGER, Y_TIP - 0.5), (R_FINGER - 0.5, Y_TIP),
        (R_BORE, Y_TIP), (R_BORE, F), (0, F), (0, F - 3.0),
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

    # Bayonet keys (locked position 0Â° / 180Â°), Y 27..31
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


# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
# PART 1C / 1B â€” unchanged v4 geometry, saved under the v4.1 prefix
# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
@contextlib.contextmanager
def v4_prefix(prefix):
    old = v4.PREFIX
    v4.PREFIX = prefix
    try:
        yield
    finally:
        v4.PREFIX = old


def build_part1c(b: Builder):
    with v4_prefix(PREFIX):
        v4.build_part1c(b)


def build_part1b(b: Builder):
    with v4_prefix(PREFIX):
        v4.build_part1b(b)


# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
# ASSEMBLY (ERM removed)
# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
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
        (COTS_DIR / "COTS_HX711_35x22.SLDPRT", 0, H_BASE - HX_D, HX_Z, False),
        (COTS_DIR / "COTS_Qi_Receiver_Coil.SLDPRT", 0, 0.3, 0, False),
        (COTS_DIR / "COTS_ESP32_C3_SuperMini.SLDPRT", -19.0, Y_P4 + 1.0, -1.5, False),
        (COTS_DIR / "COTS_MPU6050_GY521_Box.SLDPRT", 20.5, Y_P4 + 5.0, 0, False),
    ]
    assemble(b, f"{PREFIX}_Master_Assembly", comps)


# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
# MEASURE â€” stop gaps read back from the saved assembly's B-rep
# â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
def _flat_faces(comp, up, xr, zr, yr, to_asm):
    """Y (assembly, mm) of planar faces of `comp` facing +Y (up) or -Y whose bbox overlaps the XZ window."""
    arr = comp.Transform2.ArrayData
    tx, ty, tz = (arr[9] * 1000.0, arr[10] * 1000.0, arr[11] * 1000.0) if to_asm else (0.0, 0.0, 0.0)
    want = 1.0 if up else -1.0
    ys = []
    for body in (comp.GetBodies2(0) or []):
        for face in (P(body, "GetFaces") or []):
            if not P(P(face, "GetSurface"), "IsPlane"):
                continue
            n = face.Normal
            if abs(n[1] - want) > 1e-6:
                continue
            y = P(face, "GetBox")[1] * 1000.0 + ty
            if not yr[0] <= y <= yr[1]:
                continue
            # A face's bbox is not its outline (an annulus' bbox covers its hole), so probe the window
            # centre: keep the face only if its closest point to the probe is the probe itself.
            px, pz = (xr[0] + xr[1]) / 2.0 - tx, (zr[0] + zr[1]) / 2.0 - tz
            q = face.GetClosestPointOn(px / 1000.0, (y - ty) / 1000.0, pz / 1000.0)
            if math.hypot(q[0] * 1000.0 - px, q[2] * 1000.0 - pz) < 1e-3:
                ys.append(round(y, 3))
    return sorted(set(ys))


def measure(b: Builder):
    path = CAD_DIR / f"{PREFIX}_Master_Assembly.SLDASM"
    print(f"\n=== measure {path.name} ===")
    print("  ", b.t("solidworks_open_document", {"path": str(path)}))
    asm = b.doc
    asm.ForceRebuild3(True)
    comps = list(asm.GetComponents(True))

    def comp(stem):
        return next(c for c in comps if c.Name2.startswith(stem))

    cell, p4, p1 = comp("COTS_LoadCell_VLT-LCS002"), comp(f"{PREFIX}_Part4"), comp(f"{PREFIX}_Part1_")
    # Are component bodies returned in part or assembly space? The load cell's part-space Y min is 0.
    ybox = [v * 1000.0 for v in P(cell.GetBodies2(0)[0], "GetBodyBox")]
    to_asm = abs(ybox[1]) < 1.0
    print(f"   body coordinates: {'part space (+ component transform)' if to_asm else 'assembly space'}")

    rows = []
    # Down (overload) stop under the live end: cell underside vs Part 4 stop top, window around X0 Z26
    cell_bot = min(_flat_faces(cell, False, (-1, 1), (24, 28), (15, 30), to_asm))
    stop_top = max(_flat_faces(p4, True, (-1, 1), (24, 28), (15, cell_bot), to_asm))
    rows.append(("Overload stop (down): cell underside - Part 4 stop", cell_bot, stop_top, cell_bot - stop_top, OVERLOAD_GAP))
    # Bayonet key at 0Â°: key top vs leg ceiling (up stop), key bottom vs leg floor
    key_top = max(_flat_faces(p1, True, (38.7, 40.3), (-1, 1), (25, 36), to_asm))
    key_bot = min(_flat_faces(p1, False, (38.7, 40.3), (-1, 1), (25, 36), to_asm))
    ceil = min(y for y in _flat_faces(p4, False, (38.7, 40.3), (-1, 1), (25, 36), to_asm) if y > key_top - 1e-6)
    floor = max(y for y in _flat_faces(p4, True, (38.7, 40.3), (-1, 1), (20, 36), to_asm) if y < key_bot + 1e-6)
    rows.append(("Lift-off stop (up): leg ceiling - key top", ceil, key_top, ceil - key_top, KEY_GAP_UP))
    rows.append(("Key bottom - leg floor (down)", key_bot, floor, key_bot - floor, KEY_GAP_DOWN))
    # Cradle floor underside vs Part 4 rim (secondary down contact)
    cr_under = min(_flat_faces(p1, False, (37.0, 38.0), (-0.3, 0.3), (35, 45), to_asm))
    rim = max(_flat_faces(p4, True, (37.0, 38.0), (-0.3, 0.3), (30, cr_under), to_asm))
    rows.append(("Cradle floor underside - Part 4 rim", cr_under, rim, cr_under - rim, 1.0))

    print(f"\n   {'gap':52s} {'upper Y':>8s} {'lower Y':>8s} {'gap':>7s} {'design':>7s}")
    for label, hi, lo, g, d in rows:
        flag = "OK" if abs(g - d) < 0.005 else "CHECK"
        print(f"   {label:52s} {hi:8.3f} {lo:8.3f} {g:7.3f} {d:7.3f}  {flag}")

    print("\n   Interference check (re-run on the saved assembly):")
    print("   ", b.t("solidworks_check_interference"))
    b.app.CloseDoc(P(asm, "GetTitle"))


STEPS = {"part5": build_part5, "part4": build_part4, "part1": build_part1, "part1c": build_part1c,
         "part1b": build_part1b, "asm": build_assembly, "measure": measure}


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
        print("\nOutputs: mechanical/cad_models (SLDPRT/SLDASM), exports/v4.1 (STEP/STL), exports/v4.1/inspection (PNG)")
    finally:
        sys.stdout = sys.__stdout__
        log.close()


if __name__ == "__main__":
    main()
