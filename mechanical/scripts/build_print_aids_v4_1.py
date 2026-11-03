"""
build_print_aids_v4_1.py
========================
Print aids for the SmartBottle v4.1 print set (SolidWorks 2025 via Python, Builder from build_smartbottle_v3).

  coupon    Insert / hole-size test coupon (PLA). Three Part 4-style insert bosses (Ø9, top 6.5 above the bed,
            2.0 floor plate) with pilots Ø4.0 / Ø4.2 / Ø4.4 x 6 deep opening at the BED face, exactly as the
            Part 4 pilots do (same first-layer / elephant-foot condition at the hole mouth, same 0.5 bridged cap).
            Label = notch count in the -Y plate edge: 1 = Ø4.0, 2 = Ø4.2, 3 = Ø4.4.
            Plus one M4 clearance hole Ø4.5 (cradle live end) and one M5 clearance hole Ø5.5 (Part 4 fixed end),
            each through a 6.5 tall boss so the screw can be wobble-checked over a realistic length. Closes O5.
  footring  TPU non-slip foot ring for the Part 5 underside groove (R38.0..40.5 x 1.2 deep).
  part2     Re-export the unchanged v3.0 diffuser (SmartBottle_v3.0_Part2_DiffuserRing.SLDPRT) into exports/v4.1
            so the v4.1 print set is complete. That STL stays Y-up like the other v4.1 parts.

Up-axis: coupon and foot ring are modelled on the Front plane and extruded along +Z, so their SLDPRT/STEP/STL
are natively **Z-up** with the bed face at Z = 0 (no rotation needed in the slicer).

Usage:  python build_print_aids_v4_1.py [coupon] [footring] [part2]   (no args = everything)
        Console output is appended to exports/v4.1/build_log.txt.
"""

import sys
import datetime

from build_smartbottle_v3 import Builder, SolidWorksMCPServer, CAD_DIR
from build_smartbottle_v4_1 import Tee, EXPORTS, INSP, LOG, PREFIX

# ── Coupon parameters (mm) ──────────────────────────────────────────────────
PLATE_W, PLATE_H, PLATE_T = 68.0, 16.0, 2.0     # Part 4 floor is 2.0
BOSS_TOP = 6.5                                   # Part 4: floor 2.0 + boss 4.5
PILOT_DEPTH = 6.0                                # Part 4 pilot depth (insert M3 x 5 assumed 5 long)
PILOTS = [(-26.0, 4.0, 1), (-13.0, 4.2, 2), (0.0, 4.4, 3)]   # (X, Ø, notch count)
BOSS_D_INSERT = 9.0                              # Part 4 insert boss Ø9
CLEAR = [(13.5, 4.5, 11.0), (28.0, 5.5, 12.0)]   # (X, hole Ø, boss Ø): M4 Ø4.5 (cradle), M5 Ø5.5 (Part 4)
NOTCH_W, NOTCH_D, NOTCH_PITCH = 1.0, 1.5, 2.0    # through-thickness notches in the -Y edge

# ── Foot ring parameters (mm) ───────────────────────────────────────────────
GROOVE_RI, GROOVE_RO, GROOVE_DEPTH = 38.0, 40.5, 1.2  # Part 5 underside groove (build_smartbottle_v4_1)
RING_CLEAR = 0.15                                # radial clearance per side (assumed; TPU prints ~±0.1)
RING_PROUD = 0.4                                 # protrusion below the Part 5 underside
RING_RI = GROOVE_RI + RING_CLEAR                 # 38.15
RING_RO = GROOVE_RO - RING_CLEAR                 # 40.35  -> 2.2 wide
RING_H = GROOVE_DEPTH + RING_PROUD               # 1.6 = 8 layers at 0.20


def build_coupon(b: Builder):
    name = f"{PREFIX}_TestCoupon_Inserts"
    print(f"\n=== {name} ===")
    b.t("solidworks_new_part")
    # Floor plate on the bed (Front plane = Z 0), extruded +Z
    b.sketch("Front"); b.rect(0.0, 0.0, PLATE_W, PLATE_H); b.done()
    b.extrude(PLATE_T)
    b.report("plate")
    plate_top = b.plane(PLATE_T, ref="Front")
    b.sketch(plate_top)
    for x, _, _ in PILOTS:
        b.circle(x, 0.0, BOSS_D_INSERT / 2)
    for x, _, d_boss in CLEAR:
        b.circle(x, 0.0, d_boss / 2)
    b.done()
    b.extrude(BOSS_TOP - PLATE_T)
    b.report("bosses")
    # Blind pilots from the bed face (cut starts at Z 0 outside material -> auto-flips into the part if needed)
    b.sketch("Front")
    for x, d, _ in PILOTS:
        b.circle(x, 0.0, d / 2)
    b.done()
    b.cut(PILOT_DEPTH)
    b.report("pilots")
    # Clearance holes straight through
    b.sketch("Front")
    for x, d, _ in CLEAR:
        b.circle(x, 0.0, d / 2)
    b.done()
    b.cut(BOSS_TOP + 1.0)
    b.report("clearance holes")
    # Notch labels in the -Y plate edge under each pilot boss
    b.sketch("Front")
    for x, _, n in PILOTS:
        x0 = x - (n - 1) * NOTCH_PITCH / 2
        for i in range(n):
            b.rect(x0 + i * NOTCH_PITCH, -PLATE_H / 2 + NOTCH_D / 2 - 0.5, NOTCH_W, NOTCH_D + 1.0)
    b.done()
    b.cut(PLATE_T + 0.5)
    b.save_part(name, ["ISOMETRIC", "FRONT", "BACK"], rgb=(0.90, 0.85, 0.40))


def build_footring(b: Builder):
    name = f"{PREFIX}_Part5F_FootRing"
    print(f"\n=== {name} ===")
    print(f"   ring R{RING_RI:.2f}..R{RING_RO:.2f} (width {RING_RO - RING_RI:.2f}) x {RING_H:.2f} "
          f"in groove R{GROOVE_RI}..R{GROOVE_RO} x {GROOVE_DEPTH}: {RING_CLEAR} clearance/side, {RING_PROUD} proud")
    b.t("solidworks_new_part")
    b.sketch("Front"); b.circle(0.0, 0.0, RING_RO); b.circle(0.0, 0.0, RING_RI); b.done()
    b.extrude(RING_H)
    b.save_part(name, ["ISOMETRIC", "FRONT"], rgb=(0.15, 0.15, 0.15))


def export_part2(b: Builder):
    stem = "SmartBottle_v3.0_Part2_DiffuserRing"
    print(f"\n=== re-export {stem} -> exports/v4.1 ===")
    print("  ", b.t("solidworks_open_document", {"path": str(CAD_DIR / f"{stem}.SLDPRT")}))
    b.doc.ForceRebuild3(False)
    b.report(stem)
    for ext in ("STEP", "STL"):
        p = EXPORTS / f"{stem}.{ext}"
        if p.exists():
            p.unlink()
        b.t("solidworks_save_document", {"path": str(p)})
    b.t("solidworks_close_document")
    print("   [DONE] STEP + STL")


STEPS = {"coupon": build_coupon, "footring": build_footring, "part2": export_part2}


def main():
    wanted = [a.lower() for a in sys.argv[1:]] or list(STEPS)
    EXPORTS.mkdir(parents=True, exist_ok=True)
    log = open(LOG, "a", encoding="utf-8")
    sys.stdout = Tee(sys.__stdout__, log)
    print(f"\n##### {PREFIX} print aids {datetime.datetime.now():%Y-%m-%d %H:%M} steps={wanted}")
    try:
        server = SolidWorksMCPServer()
        if not server.connection.connect():
            sys.exit("[!] SolidWorks connection failed")
        server.connection.app.Visible = True
        server.connection.app.CloseAllDocuments(True)
        b = Builder(server, EXPORTS, INSP)
        for step in wanted:
            STEPS[step](b)
    finally:
        sys.stdout = sys.__stdout__
        log.close()


if __name__ == "__main__":
    main()
