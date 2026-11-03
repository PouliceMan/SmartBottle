"""
build_smartbottle_v4_3E.py
==========================
SmartBottle v4.3E = concept E (2026-10-28): the collet cradle becomes a rigid cup, and a thin PLA sleeve made for one
tumbler OD drops into it. The sleeve holds the tumbler with 8 vertical ribs (radial interference RIB_INTERF). It replaces
the 12 collet fingers + threaded collar (1B) + grip ring (1C), and its floor takes over the floor-tray role (1D).
The v4.2 / v4.1 / v4 / v3 scripts are imported and left untouched. Part 4, Part 5 and the diffuser are the v4.2 files.
Design record: mechanical/v4_design_review.md section 13.

  Part 1 (cradle E)  v4.2 lower half unchanged: skirt R40.5..43 with the O17 drip land, bayonet keys Y 27..31, relief
                     channels, flutes, live-end boss (face Y 34.7 = print z 12.70), M4 holes D4.5 + counterbores D7.9 x 4.2.
                     New: cup wall R39.5..43 from the floor (Y 42) to the rim (Y 72 = v4.2 finger-tip height), 2 bayonet
                     L-slots for the sleeve lugs, 2 thumb notches at the rim (+-Z), rim chamfers. No thread, no slits, and
                     no O31 scallop (the M4 head at Z 35 reaches R38.5 < R39.5 bore).
  Sleeve (1S)        ring wall SLEEVE_T around a bore D + 2*RIB_GAP, 8 ribs with crest D - 2*RIB_INTERF over RIB_LEN near
                     the top (lead-in RIB_LEAD, 45 deg bottom end), 8 outer pads (slip fit in the cup, also the bending
                     supports), 2 bayonet lugs at the bottom, floor SLEEVE_FLOOR. All radii follow the tumbler OD D.
  Gauge rings        same section as the sleeve (no floor, no lugs), GAUGE_H tall, D = 70.0 .. 74.0 in 0.5 steps.
                     Size code: k = (D - 70)/0.5 notches in the top edge (0 = D70.0 ... 8 = D74.0), at the pads.

Axes: product parts are Y-up (assembly frame, Y 0 = table). The sleeve and the gauge rings have their bottom face at Y 0.

Usage (SolidWorksMCP venv python, from a short working dir such as %TEMP%):
    python build_smartbottle_v4_3E.py                         everything with D = 72.0 (part1 sleeve gauge asm measure)
    python build_smartbottle_v4_3E.py part1 sleeve asm measure
    python build_smartbottle_v4_3E.py --tumbler-od 71.4       ONE-COMMAND SLEEVE REBUILD: sleeve D71.4 (SLDPRT/STEP/STL)
                                                              + its print project print/SB_PLA_H2S_sleeve_D714.gcode.3mf
    options: --interference 0.25 (radial, per rib)  --no-print (skip slicing after --tumbler-od)
             --gauge-ods 73.5 74.0 (with the step `gauge`: rebuild only these rings)
Console output is appended to cad_models/exports/v4.3E/build_log.txt.
"""

import os
import sys
import json
import math
import argparse
import datetime
import subprocess
from pathlib import Path

import build_smartbottle_v4 as v4
from build_smartbottle_v3 import Builder, SolidWorksMCPServer, assemble, sk_top, P, CAD_DIR, COTS_DIR
from build_smartbottle_v4 import (sector, H_BASE, Y_LED, Y_DIFF, Y_P4, Y_LC_TOP, F, Y_TIP, BAYONET_TWIST, DIFFUSER)
from build_smartbottle_v4_1 import (Tee, _flat_faces, KEY_Y0, KEY_Y1, KEY_GAP_UP, KEY_GAP_DOWN, OVERLOAD_GAP,
                                    RELIEF_R, FLUTE_R, DRIP_BEVEL, HX_D, HX_Z)
from build_smartbottle_v4_2 import (M4_Z, M4_CBORE_D, M4_CBORE_DEPTH, M4_HEAD_D, _volume, cut_checked)

PREFIX = "SmartBottle_v4.3E"
V42 = "SmartBottle_v4.2"
EXPORTS = CAD_DIR / "exports" / "v4.3E"
INSP = EXPORTS / "inspection"
LOG = EXPORTS / "build_log.txt"
SCRIPTS = Path(__file__).resolve().parent
SYSTEM_PY = r"C:\Python314\python.exe"            # has trimesh + numpy (the SolidWorksMCP venv does not)

# -- Tumbler (the only product-specific input) --------------------------------------------------------------
TUMBLER_OD = 72.0                    # DEFAULT, assumed: real OD unknown (T3). Rebuild with --tumbler-od.
GAUGE_ODS = [70.0 + 0.5 * i for i in range(9)]       # 70.0 .. 74.0

# -- Cup (cradle E), assembly Y ---------------------------------------------------------------------------
R_OUT = 43.0                         # = v4.2 skirt / collar OD 86 (envelope <= 86)
R_CUP = 39.5                         # cup bore D79.0: fixed for every tumbler D70..74 (the sleeve pads adapt)
Y_RIM = Y_TIP                        # 72.0 = v4.2 finger-tip height (height not above v4.2)
RIM_CH_IN, RIM_CH_OUT = 0.8, 0.6     # 45 deg rim chamfers (sleeve lead-in / edge break)
THUMB_R = 8.0                        # thumb notches: half-disc R8 at the rim, at +-Z (90 / 270 deg)

# -- Sleeve bayonet (cup L-slots + sleeve lugs) --------------------------------------------------------------
LUG_ANGLES = (0.0, 180.0)            # locked lug positions (model angle atan2(Z, X))
LOCK_TURN = 20.0                     # entry slot at +20 deg; lock = turn the sleeve CCW seen from above (angle decreasing)
LUG_H = 3.0                          # lug height above the sleeve bottom
LUG_GAP_UP = 0.4                     # lug top -> pocket ceiling (sleeve axial play in the locked position)
R_LUG = 40.4                         # lug outer radius: 0.9 radial overlap with the R39.5 bore ledge
R_POCKET = 40.7                      # pocket / slot outer radius (0.3 radial clearance to the lug); cup wall left 2.3
LUG_W = 8.0                          # lug chord width at R_LUG
SLOT_CLEAR = 0.5                     # tangential clearance per side, lug in slot / pocket (mm at R_POCKET)
Y_POCKET_TOP = F + LUG_H + LUG_GAP_UP                # 45.4 (print z 23.4): flat 1.2 overhang, needs no support

# -- Sleeve section (radial, mm; D = tumbler OD) --------------------------------------------------------------
SLEEVE_T = 1.6                       # ring wall: 4 perimeters at 0.4 (Arachne). It is the spring: bends between pads
RIB_GAP = 0.3                        # radial gap tumbler <-> bore between the ribs (drip path, no line contact)
RIB_INTERF = 0.25                    # radial interference per rib (assumed, tune from the gauge / T4)
RIB_N = 8                            # ribs at 22.5 + 45 i deg; pads at 45 i deg (one pad between every two ribs)
RIB_W_BASE, RIB_W_CREST = 2.0, 1.0   # rib chord width at the bore / at the crest
RIB_LEN = 8.0                        # crest length (axial): sets the grip force (section 13.4 of the review)
RIB_LEAD = 3.5                       # lead-in at the top of the ribs: 0.55 over 3.2 = 9.8 deg from vertical (insertion force, section 13.4)
PAD_W = 3.0                          # pad chord width
PAD_CLEAR = 0.2                      # radial slip clearance pad -> cup bore
R_PAD = R_CUP - PAD_CLEAR            # 39.3
SLEEVE_FLOOR = 1.2                   # 6 layers: drip catcher, covers the M4 heads (old 1D tray role)
SLEEVE_TOP_DROP = 0.2                # sleeve top 0.2 below the cup rim
SLEEVE_H = Y_RIM - SLEEVE_TOP_DROP - F               # 29.8
SLEEVE_CH = 0.4                      # bottom outer chamfer (elephant foot / cup corner)
GAUGE_H = 6.0
GAUGE_NOTCH = 1.0                    # size-code notch depth in the top edge
GAUGE_NOTCH_W = 2.0


def radii(d, interf=None):
    interf = RIB_INTERF if interf is None else interf
    rb = d / 2 + RIB_GAP                     # bore between the ribs
    rc = d / 2 - interf                      # rib crest
    ro = rb + SLEEVE_T                       # ring outer
    if R_PAD - ro < 0.1:
        raise ValueError(f"D{d}: ring outer R{ro:.2f} leaves no pad to the R{R_CUP} cup bore (max D ~ {2 * (R_PAD - 0.1 - SLEEVE_T - RIB_GAP):.1f})")
    return rb, rc, ro


def sleeve_name(d):
    return f"{PREFIX}_Sleeve_D{int(round(d * 10))}"


def gauge_name(d):
    return f"{PREFIX}_Gauge_D{int(round(d * 10))}"


def revolve_cut_y(b: Builder, poly, label, min_removed=0.0):
    """Revolve-cut a closed (r, y) polygon about the Y axis (Front sketch: (x, y) -> (X, Y))."""
    v0 = _volume(b)
    b.sketch("Front")
    ys = [p[1] for p in poly]
    b.t("solidworks_sketch_centerline", {"x1": 0.0, "y1": min(ys) - 5.0, "x2": 0.0, "y2": max(ys) + 5.0})
    b.poly(poly)
    b.done()
    b.t("solidworks_cut_revolve", {"angle": 360.0})
    removed = v0 - _volume(b)
    print(f"   [cut-check] {label}: removed {removed:.1f} mm3")
    if removed <= min_removed:
        raise RuntimeError(f"revolve cut '{label}' removed {removed:.2f} mm3 (expected > {min_removed})")
    return removed


def rib_poly(a_deg, rb, rc):
    """Rib section (Top-type sketch points): chord 2.0 at rb + 0.05 (inside the wall), chord 1.0 at the crest rc."""
    a = math.radians(a_deg)
    c, s = math.cos(a), math.sin(a)
    pts = []
    for r, w in ((rb + 0.05, -RIB_W_BASE / 2), (rc, -RIB_W_CREST / 2), (rc, RIB_W_CREST / 2), (rb + 0.05, RIB_W_BASE / 2)):
        x, z = r * c - w * s, r * s + w * c
        pts.append(sk_top(x, z))
    return pts


# =============================================================================================================
# SLEEVE / GAUGE RING (local Y-up, bottom face = 0)
# =============================================================================================================
def ribbed_ring(b: Builder, d, h, floor, lugs, interf=None):
    rb, rc, ro = radii(d, interf)
    hr = rb - rc
    print(f"   D{d:.1f}: bore R{rb:.2f}, rib crest R{rc:.2f} (rib {hr:.2f} high, interference {rb - RIB_GAP - rc:.2f}), "
          f"ring R{rb:.2f}..R{ro:.2f}, pads to R{R_PAD:.2f} ({R_PAD - ro:.2f} high)")
    # 1 ring + floor (revolve)
    prof = [(ro - SLEEVE_CH, 0.0), (ro, SLEEVE_CH), (ro, h), (rb, h)]
    prof += [(rb, floor), (0.0, floor), (0.0, 0.0), (ro - SLEEVE_CH, 0.0)] if floor else [(rb, 0.0), (ro - SLEEVE_CH, 0.0)]
    b.revolve(prof, h)
    # 2 pads (outer, at 45 i deg): slip fit in the cup and bending supports of the ring
    half = math.degrees(PAD_W / 2 / R_PAD)
    b.sketch("Top")
    for i in range(RIB_N):
        a = 360.0 / RIB_N * i
        b.poly(sector(ro - 0.05, R_PAD, a - half, a + half, step=1.0))
    b.done()
    b.extrude(h)
    # 3 bayonet lugs
    if lugs:
        lh = math.degrees(LUG_W / 2 / R_LUG)
        b.sketch("Top")
        for a in LUG_ANGLES:
            b.poly(sector(ro - 0.05, R_LUG, a - lh, a + lh, step=1.0))
        b.done()
        b.extrude(LUG_H)
    # 4 ribs: full-height prisms from just below the crest band, trimmed by two revolve cuts
    y_lead = h - RIB_LEAD                                    # crest top
    y_cb = y_lead - RIB_LEN if floor else max(hr + 0.1, y_lead - RIB_LEN)   # crest bottom
    y_r0 = y_cb - hr + 0.1                                   # 45 deg line meets R(rb - 0.05) at y_r0 - 0.05
    y_pl = max(0.0, y_r0 - 0.3)
    pl = b.plane(y_pl) if y_pl > 0 else "Top"
    b.sketch(pl)
    for i in range(RIB_N):
        b.poly(rib_poly(360.0 / RIB_N * (i + 0.5), rb, rc))
    b.done()
    b.extrude(h - y_pl)
    #    lead-in cone: from (rc, y_lead) to (rb, h - 0.3), extended past the top face
    slope = hr / (RIB_LEAD - 0.3)
    p2 = (rc - 0.05, y_lead - 0.05 / slope)
    p3 = (rc + (h + 0.5 - y_lead) * slope, h + 0.5)
    revolve_cut_y(b, [(rc - 1.0, p2[1]), p2, p3, (rc - 1.0, h + 0.5)], "rib lead-in")
    #    45 deg bottom end of the ribs (printable without support)
    q3 = (rb - 0.05, y_r0 - 0.05)
    q4 = (rc - 1.0, q3[1] + (q3[0] - (rc - 1.0)))
    revolve_cut_y(b, [(rc - 1.0, y_pl - 0.5), (rb - 0.05, y_pl - 0.5), q3, q4], "rib bottom 45 deg")
    print(f"   ribs: crest Y {y_cb:.2f}..{y_lead:.2f} ({y_lead - y_cb:.2f} long), lead-in to Y {h - 0.3:.2f}, 45 deg end from Y {y_r0 - 0.05:.2f}")
    return rb, rc, ro


def build_sleeve(b: Builder, d=None, interf=None):
    d = TUMBLER_OD if d is None else d
    name = sleeve_name(d)
    print(f"\n=== {name} ===  tumbler D{d:.2f}, H {SLEEVE_H:.1f}, floor {SLEEVE_FLOOR}, wall {SLEEVE_T}")
    b.t("solidworks_new_part")
    ribbed_ring(b, d, SLEEVE_H, SLEEVE_FLOOR, True, interf)
    b.save_part(name, ["ISOMETRIC", "TOP"], rgb=(0.95, 0.75, 0.30))
    return name


def build_gauge(b: Builder):
    for d in GAUGE_ODS:
        name = gauge_name(d)
        k = int(round((d - 70.0) / 0.5))
        print(f"\n=== {name} ===  H {GAUGE_H}, size code {k} notch(es)")
        b.t("solidworks_new_part")
        rb, rc, ro = ribbed_ring(b, d, GAUGE_H, 0.0, False)
        if k:
            top = b.plane(GAUGE_H)
            b.sketch(top)
            for j in range(k):
                a = 360.0 / RIB_N * j
                hw = math.degrees(GAUGE_NOTCH_W / 2 / ro)
                b.poly(sector(rb - 0.5, R_PAD + 0.5, a - hw, a + hw, step=1.0))
            b.done()
            b.cut(GAUGE_NOTCH)                    # from the top face: down (auto-flips if needed)
        b.save_part(name, ["ISOMETRIC"], rgb=(0.95, 0.75, 0.30))


# =============================================================================================================
# PART 1 - CRADLE E (assembly coordinates)
# =============================================================================================================
def build_part1(b: Builder):
    name = f"{PREFIX}_Part1_Cradle"
    print(f"\n=== {name} ===  cup bore D{2 * R_CUP:.1f}, wall {R_OUT - R_CUP:.1f}, rim Y {Y_RIM}")
    b.t("solidworks_new_part")
    # 1 base revolve: v4.2 floor + skirt, cup wall only up to the pocket ceiling (so the pocket cut starts at a top face)
    b.revolve([
        (0, F - 3.0), (40.5, F - 3.0),            # floor underside (1 mm above the Part 4 rim)
        (40.5, 22.0 + DRIP_BEVEL),                # skirt inner face
        (40.5 + DRIP_BEVEL, 22.0), (R_OUT, 22.0), # O17 drip edge / land
        (R_OUT, Y_POCKET_TOP), (R_CUP, Y_POCKET_TOP),
        (R_CUP, F), (0, F), (0, F - 3.0),
    ], Y_POCKET_TOP)
    under = b.plane(F - 3.0)
    boss_bottom = b.plane(Y_LC_TOP)
    key_top = b.plane(KEY_Y1)
    pocket_top = b.plane(Y_POCKET_TOP)
    rim = b.plane(Y_RIM)

    # 2 bayonet pockets (sleeve lock), cut DOWN from the current top face Y 45.4 to the floor Y 42
    sh = math.degrees(SLOT_CLEAR / R_POCKET) + math.degrees(LUG_W / 2 / R_LUG)
    b.sketch(pocket_top)
    for a in LUG_ANGLES:
        b.poly(sector(R_CUP - 0.5, R_POCKET, a - sh, a + LOCK_TURN + sh, step=1.0))
    b.done()
    v0 = _volume(b)
    b.cut(Y_POCKET_TOP - F)
    exp = 2 * math.radians(LOCK_TURN + 2 * sh) / 2 * (R_POCKET ** 2 - R_CUP ** 2) * (Y_POCKET_TOP - F)
    print(f"   [cut-check] pockets: removed {v0 - _volume(b):.1f} mm3 (expected ~{exp:.1f})")

    # 3 cup wall above the pocket ceiling, up to the rim
    b.sketch(pocket_top); b.circle(0, 0, R_OUT); b.circle(0, 0, R_CUP); b.done()
    b.extrude(Y_RIM - Y_POCKET_TOP)
    b.report("cup wall")

    # 4 vertical entry slots at +LOCK_TURN, rim -> pocket
    b.sketch(rim)
    for a in LUG_ANGLES:
        b.poly(sector(R_CUP - 0.5, R_POCKET, a + LOCK_TURN - sh, a + LOCK_TURN + sh, step=1.0))
    b.done()
    v0 = _volume(b)
    b.cut(Y_RIM - Y_POCKET_TOP + 0.05)
    exp = 2 * math.radians(2 * sh) / 2 * (R_POCKET ** 2 - R_CUP ** 2) * (Y_RIM - Y_POCKET_TOP)
    print(f"   [cut-check] entry slots: removed {v0 - _volume(b):.1f} mm3 (expected ~{exp:.1f})")

    # 5 rim chamfers (revolve cuts with the 45 deg line extended past the faces)
    ci, co = RIM_CH_IN, RIM_CH_OUT
    revolve_cut_y(b, [(R_CUP - 0.5, Y_RIM - ci - 0.5), (R_CUP + ci + 0.5, Y_RIM + 0.5), (R_CUP - 0.5, Y_RIM + 0.5)],
                  "rim inner chamfer")
    revolve_cut_y(b, [(R_OUT + 0.5, Y_RIM - co - 0.5), (R_OUT + 0.5, Y_RIM + 0.5), (R_OUT - co - 0.5, Y_RIM + 0.5)],
                  "rim outer chamfer")

    # 6 live-end boss + M4 clearance holes + counterbores (as v4.2)
    b.sketch(under); b.rect(*sk_top(0, 26.5), 14.0, 25.0); b.done()
    b.extrude(F - 3.0 - Y_LC_TOP, reverse=True)
    b.sketch(boss_bottom)
    for z in M4_Z:
        b.circle(*sk_top(0, z), 2.25)            # D4.5: M4 clearance; also takes M3 (+ ISO 7089 washer D7 in the D7.9 cbore)
    b.done()
    b.cut(F - Y_LC_TOP)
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
        print(f"   [cut-check] counterbore Z {z}: removed {removed:.1f} mm3 (expected ~{expect:.1f})")
        if not 0.9 * expect <= removed <= 1.15 * expect:
            raise RuntimeError("counterbore revolve cut removed an unexpected volume")
    for z in M4_Z:
        print(f"   M4 head at Z {z}: outer radius {z + M4_HEAD_D / 2:.2f} vs cup bore R{R_CUP} -> "
              f"{'clear by %.2f (no O31 scallop needed)' % (R_CUP - z - M4_HEAD_D / 2)}")

    # 7 bayonet keys Y 27..31 (as v4.2)
    b.sketch(key_top)
    for x in (39.5, -39.5):
        b.rect(x, 0, 2.0, 3.0)
    b.done()
    b.extrude(KEY_Y1 - KEY_Y0, reverse=True)

    # 8 skirt relief channels: cut UP from the skirt bottom plane (Y 22), so the direction is unambiguous
    half_bar = math.degrees(7.35 / 40.5)
    skirt_bot = b.plane(22.0)
    b.sketch(skirt_bot)
    b.poly(sector(40.0, RELIEF_R, -90.0 - half_bar, -90.0 + BAYONET_TWIST + half_bar))
    b.poly(sector(40.0, RELIEF_R, 90.0 - half_bar, 90.0 + BAYONET_TWIST + half_bar))
    b.done()
    v0 = _volume(b)
    b.cut(Y_LC_TOP + 1.3 - 22.0, reverse=True)
    print(f"   [cut-check] relief channels: removed {v0 - _volume(b):.1f} mm3")

    # 9 grip flutes in the skirt only (Y 22..42), cut UP from the skirt bottom plane
    b.sketch(skirt_bot)
    for i in range(18):
        a = i * 20.0
        if a in (80.0, 100.0, 260.0, 280.0):
            continue
        b.circle(FLUTE_R * math.cos(math.radians(a)), FLUTE_R * math.sin(math.radians(a)), 1.0)
    b.done()
    v0 = _volume(b)
    b.cut(F - 22.0, reverse=True)
    print(f"   [cut-check] flutes: removed {v0 - _volume(b):.1f} mm3")

    # 10 thumb notches at the rim (+-Z), through each wall from the Front plane
    for rev in (False, True):
        v0 = _volume(b)
        b.sketch("Front"); b.circle(0.0, Y_RIM, THUMB_R); b.done()
        b.cut(0, reverse=rev, through=True)
        print(f"   [cut-check] thumb notch reverse={rev}: removed {v0 - _volume(b):.1f} mm3")

    b.save_part(name, ["ISOMETRIC", "FRONT", "BOTTOM", "TOP"], rgb=(0.92, 0.92, 0.90))


# =============================================================================================================
# ASSEMBLY + MEASURE
# =============================================================================================================
def build_assembly(b: Builder):
    comps = [
        (CAD_DIR / f"{V42}_Part5_Baseplate.SLDPRT", 0, 0, 0, False),
        (COTS_DIR / "COTS_WS2812B_Ring_86x72.SLDPRT", 0, Y_LED, 0, True),
        (DIFFUSER, 0, Y_DIFF, 0, True),
        (CAD_DIR / f"{V42}_Part4_MidChassis.SLDPRT", 0, Y_P4, 0, True),
        (COTS_DIR / "COTS_LoadCell_VLT-LCS002.SLDPRT", 0, v4.Y_LC, 0, False),
        (CAD_DIR / f"{PREFIX}_Part1_Cradle.SLDPRT", 0, 0, 0, True),
        (CAD_DIR / f"{sleeve_name(TUMBLER_OD)}.SLDPRT", 0, F, 0, True),
        (COTS_DIR / "COTS_LiPo_TW102050.SLDPRT", 0, H_BASE - 10.5, 0, False),
        (COTS_DIR / "COTS_TP4056_Module.SLDPRT", 0, H_BASE - 6.2, 27.25, False),
        (COTS_DIR / "COTS_HX711_35x22.SLDPRT", 0, H_BASE - HX_D, HX_Z, False),
        (COTS_DIR / "COTS_Qi_Receiver_Coil.SLDPRT", 0, 0.3, 0, False),
        (COTS_DIR / "COTS_ESP32_C3_SuperMini.SLDPRT", -19.0, Y_P4 + 1.0, -1.5, False),
        (COTS_DIR / "COTS_MPU6050_GY521_Box.SLDPRT", 20.5, Y_P4 + 5.0, 0, False),
    ]
    assemble(b, f"{PREFIX}_Master_Assembly", comps)


def measure(b: Builder):
    path = CAD_DIR / f"{PREFIX}_Master_Assembly.SLDASM"
    print(f"\n=== measure {path.name} ===")
    print("  ", b.t("solidworks_open_document", {"path": str(path)}))
    asm = b.doc
    asm.ForceRebuild3(True)
    comps = list(asm.GetComponents(True))

    def comp(stem):
        return next(c for c in comps if c.Name2.startswith(stem))

    cell, p4 = comp("COTS_LoadCell_VLT-LCS002"), comp(f"{V42}_Part4")
    p1, sl = comp(f"{PREFIX}_Part1_"), comp(f"{PREFIX}_Sleeve")
    ybox = [v * 1000.0 for v in P(cell.GetBodies2(0)[0], "GetBodyBox")]
    to_asm = abs(ybox[1]) < 1.0
    rows = []
    cell_bot = min(_flat_faces(cell, False, (-1, 1), (24, 28), (15, 30), to_asm))
    stop_top = max(_flat_faces(p4, True, (-1, 1), (24, 28), (15, cell_bot), to_asm))
    rows.append(("Overload stop (down): cell underside - Part 4 stop", cell_bot, stop_top, OVERLOAD_GAP))
    key_top = max(_flat_faces(p1, True, (38.7, 40.3), (-1, 1), (25, 36), to_asm))
    key_bot = min(_flat_faces(p1, False, (38.7, 40.3), (-1, 1), (25, 36), to_asm))
    ceil = min(y for y in _flat_faces(p4, False, (38.7, 40.3), (-1, 1), (25, 36), to_asm) if y > key_top - 1e-6)
    floor = max(y for y in _flat_faces(p4, True, (38.7, 40.3), (-1, 1), (20, 36), to_asm) if y < key_bot + 1e-6)
    rows.append(("Lift-off stop (up): leg ceiling - key top", ceil, key_top, KEY_GAP_UP))
    rows.append(("Key bottom - leg floor (down)", key_bot, floor, KEY_GAP_DOWN))
    cr_under = min(_flat_faces(p1, False, (37.0, 38.0), (-0.3, 0.3), (35, 45), to_asm))
    rim = max(_flat_faces(p4, True, (37.0, 38.0), (-0.3, 0.3), (30, cr_under), to_asm))
    rows.append(("Cradle floor underside - Part 4 rim", cr_under, rim, 1.0))
    lug_top = max(_flat_faces(sl, True, (39.7, 40.2), (-0.3, 0.3), (42, 47), to_asm))
    pk_ceil = min(_flat_faces(p1, False, (39.7, 40.2), (-0.3, 0.3), (lug_top, 50), to_asm))
    rows.append(("Sleeve lug top - cup pocket ceiling (up)", pk_ceil, lug_top, LUG_GAP_UP))
    sl_bot = min(_flat_faces(sl, False, (10, 20), (-0.5, 0.5), (40, 45), to_asm))
    cup_fl = max(_flat_faces(p1, True, (10, 20), (-0.5, 0.5), (38, sl_bot + 0.01), to_asm))
    rows.append(("Sleeve floor underside - cup floor (seated)", sl_bot, cup_fl, 0.0))
    print(f"\n   {'gap':52s} {'upper Y':>8s} {'lower Y':>8s} {'gap':>7s} {'design':>7s}")
    for label, hi, lo, d in rows:
        g = hi - lo
        print(f"   {label:52s} {hi:8.3f} {lo:8.3f} {g:7.3f} {d:7.3f}  {'OK' if abs(g - d) < 0.005 else 'CHECK'}")
    rb, rc, ro = radii(TUMBLER_OD)
    print(f"   radial (design): pad R{R_PAD} -> cup bore R{R_CUP} = {R_CUP - R_PAD:.2f}; lug R{R_LUG} -> pocket R{R_POCKET} = "
          f"{R_POCKET - R_LUG:.2f}; lug overlap on the bore ledge {R_LUG - R_CUP:.2f}; sleeve top Y {F + SLEEVE_H:.1f} vs rim {Y_RIM}")
    print("\n   Interference check (re-run on the saved assembly):")
    print("   ", b.t("solidworks_check_interference"))
    b.app.CloseDoc(P(asm, "GetTitle"))


def slice_sleeve(d):
    """Re-slice the sleeve-only print project with the system python (trimesh lives there)."""
    cmd = [SYSTEM_PY, str(SCRIPTS / "build_print_projects_v4_3E.py"), "--sleeve", f"{d:.1f}"]
    print(f"\n   slicing: {' '.join(cmd)}")
    p = subprocess.run(cmd, cwd=os.environ.get("TEMP", r"C:\Temp"), capture_output=True, text=True)
    print(p.stdout[-3000:], p.stderr[-2000:])
    if p.returncode:
        raise RuntimeError("sleeve slicing failed")


STEPS = {"part1": build_part1, "sleeve": build_sleeve, "gauge": build_gauge, "asm": build_assembly, "measure": measure}


def main():
    global RIB_INTERF
    ap = argparse.ArgumentParser()
    ap.add_argument("steps", nargs="*")
    ap.add_argument("--tumbler-od", type=float)
    ap.add_argument("--interference", type=float)
    ap.add_argument("--no-print", action="store_true")
    ap.add_argument("--gauge-ods", type=float, nargs="+", help="rebuild only these gauge rings")
    a = ap.parse_args()
    if a.gauge_ods:
        GAUGE_ODS[:] = a.gauge_ods
    if a.interference is not None:
        RIB_INTERF = a.interference
    if a.tumbler_od is not None:
        radii(a.tumbler_od)                         # range check before SolidWorks starts
    wanted = [s.lower() for s in a.steps] or (["sleeve"] if a.tumbler_od else list(STEPS))
    EXPORTS.mkdir(parents=True, exist_ok=True)
    log = open(LOG, "a", encoding="utf-8")
    sys.stdout = Tee(sys.__stdout__, log)
    print(f"\n##### {PREFIX} build {datetime.datetime.now():%Y-%m-%d %H:%M} steps={wanted} "
          f"tumbler_od={a.tumbler_od or TUMBLER_OD} interference={RIB_INTERF}")
    try:
        server = SolidWorksMCPServer()
        if not server.connection.connect():
            sys.exit("[!] SolidWorks connection failed")
        server.connection.app.Visible = True
        server.connection.app.CloseAllDocuments(True)
        b = Builder(server, EXPORTS, INSP)
        for step in wanted:
            if step == "sleeve":
                build_sleeve(b, a.tumbler_od or TUMBLER_OD)
            else:
                STEPS[step](b)
        if a.tumbler_od and not a.no_print:
            slice_sleeve(a.tumbler_od)
        print("\nOutputs: mechanical/cad_models (SLDPRT/SLDASM), exports/v4.3E (STEP/STL), exports/v4.3E/inspection (PNG)")
    finally:
        sys.stdout = sys.__stdout__
        log.close()


if __name__ == "__main__":
    main()
