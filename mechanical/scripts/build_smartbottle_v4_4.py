"""
build_smartbottle_v4_4.py
=========================
SmartBottle v4.4 (2026-11-23): kit tare switch, wire paths, USB-C wall. Part 5 and Part 4 only; the cradle E, sleeve
and diffuser are the v4.3E / v3.0 files. The v4.1 build_part5 / build_part4 are copied here and edited; the
v4.1 / v4.2 / v4.3E scripts are imported and left untouched. Design record: mechanical/v4_design_review.md section 14.

Part 5 (baseplate, Y-up, H 14, R43)
  G   underside non-slip groove R38..40.5 x 1.2 removed (stick-on rubber feet instead, user 2026-11-23).
  SW  kit 12 x 12 tactile switch + round cap, side-mounted, cap axis +X at Y = SW_Y. Body pocket open to the top
      (switch + cap drop in from above as one unit; a closed cap hole cannot be assembled because the D13 flange is
      bigger than the D11.8 hole). Solid back ledge between the two pin rows takes the radial press force; pin zones
      2.8 deep beside the ledge; wire notches from the pin zones into the battery end gap. Cap hole = U-slot D11.8
      open to the top (the LED ring covers it), flange pocket D13.4 behind the wall lip.
  BAT battery pocket shifted BATT_SHIFT toward -X so the switch pins (2.5) fit untrimmed with a 1.6 wall.
  USB TP4056 pocket: total length 28.5 kept (press fit). PCB zone Z 13..40.5 with 1 x 1 chamfers at the outer corners,
      socket nose 10.0 wide at Z 40.5..41.5 below a lintel (Y 13..14), so the board goes in nose-first.
  E-6 centre channel 1.5 deeper under the PCB: the two 2.5-wide side ledges are the stand-offs (PCB and window heights
      unchanged, no PLA under the IC). Printed upside down, so the ledges are bridges, not hanging ribs.
  W   wire well X -15..-9.25, Z 15..21 next to the TP4056 pocket; trough Z -14..-11 from the battery end gap along the
      HX711 pocket edge (IMU + switch bundle); LED-ring bulk-capacitor pocket under the ring feed notch D.
Part 4 (mid-chassis, local Y = assembly Y - 14)
  hole A (-11, 26) D8 -> (-12, 18) D6 over the well; hole B (-13, -27) D8 kept; LED notch kept;
  IMU hole D3.5 into the battery end gap; O16 cable-tie anchor 2 x D2.2 beside the fixed-end pedestal.

Values marked (assumed) are not measured. Usage (SolidWorksMCP venv python, from %TEMP%):
    python build_smartbottle_v4_4.py [cots] [part5] [part4] [asm] [measure] [holes]     (no args = all)
Console output is appended to cad_models/exports/v4.4/build_log.txt.
"""

import sys
import math
import datetime

import build_smartbottle_v4 as v4
from build_smartbottle_v3 import Builder, SolidWorksMCPServer, assemble, sk_top, P, CAD_DIR, COTS_DIR
from build_smartbottle_v4 import (sector, H_BASE, Y_LED, Y_DIFF, Y_P4, SPIGOT_H, LC_BOTTOM_LOCAL, LC_H, F,
                                  BAYONET_TWIST, DIFFUSER)
from build_smartbottle_v4_1 import (Tee, _flat_faces, KEY_Y0, KEY_Y1, KEY_GAP_UP, KEY_GAP_DOWN, OVERLOAD_GAP,
                                    SCREWS, FLANGE_LAND, HX_W, HX_L, HX_D, HX_Z)
from build_smartbottle_v4_2 import _volume, cut_checked
import build_smartbottle_v4_3E as e

PREFIX = "SmartBottle_v4.4"
EXPORTS = CAD_DIR / "exports" / "v4.4"
INSP = EXPORTS / "inspection"
LOG = EXPORTS / "build_log.txt"
SWITCH_PART = "COTS_Tactile12_Cap"
TP_PART = "COTS_TP4056_USBC_v44"      # envelope from the user data 2026-11-23 (replaces the v3 17.3 x 28.15 block)
TP_PCB_W, TP_PCB_L, TP_PCB_T = 16.5, 27.5, 1.2   # PCB (listing 27.5 x 16.5; thickness assumed)
TP_SOCK_W, TP_SOCK_L, TP_SOCK_TOP = 9.0, 7.5, 12.0  # USB-C socket (width/length assumed), top 1 mm below window top
TP_SOCK_OVER = 1.0                   # socket overhang past the PCB end (28.5 - 27.5)

R_OUT = 43.0

# -- Battery TW102050 (50 x 20 x 10 + PCM, assumed listing) -----------------------------------------------------
BATT_L, BATT_W, BATT_D = 56.0, 22.0, 10.5
BATT_SHIFT = -2.0                    # pocket X -30..26 (was -28..28): room for the switch pins (max allowed 2.0)
BATT_X0, BATT_X1 = BATT_SHIFT - BATT_L / 2, BATT_SHIFT + BATT_L / 2

# -- Kit tactile switch 12 x 12 + round cap (user measurements 2026-11-23; pin layout assumed) -----------------
SW_BODY = 12.0                       # body 12 x 12 x 3.7
SW_BODY_H = 3.7
SW_PIN_L = 2.5                       # pins add 2.5 below the body (6.2 total incl. stem)
SW_STACK = 11.9                      # body bottom -> cap top, cap fitted
SW_CAP_T = 5.7                       # cap total
SW_FLANGE_D, SW_FLANGE_T = 13.0, 1.3
SW_CAP_D = 11.4
SW_STEM_D = 3.5                      # (assumed) plunger stem, only used in the COTS placeholder
SW_PIN_PITCH_Z, SW_PIN_PITCH_Y = 12.5, 5.0   # (assumed) typical 12 x 12 THT layout, pins 0.7 square
SW_PIN_W = 0.7
SW_Y = 7.3                           # cap axis height: flange top 13.8 stays below the Part 5 top (14)
SW_CLEAR = 0.2                       # per side: body pocket 12.4, flange pocket 13.4
CAP_HOLE_D = 11.8                    # cap cylinder D11.4 + 0.2 per side
CAP_RECESS = 0.3                     # cap top below the outer surface, measured at the cap RIM (cap never proud)
SW_AX_CLEAR = 0.3                    # axial room in front of the body top
FLANGE_AX_CLEAR = 0.1                # flange top -> wall lip
FLANGE_TRAVEL = 0.6                  # room behind the flange for the press stroke
PIN_ZONE = 2.8                       # pin/solder zone behind the body back face (pins 2.5 untrimmed)
PIN_ZONE_Z = (4.75, 7.2)             # |Z| band of each pin-row pocket; |Z| < 4.75 = solid back ledge
PIN_ZONE_FWD = 1.0                   # pin zone runs 1.0 forward along the body sides (leg bends)
SW_NOTCH_W, SW_NOTCH_D = 2.0, 3.0    # wire notch pin zone -> battery end gap (top 3 mm)
X_RIM = math.sqrt(R_OUT ** 2 - (SW_CAP_D / 2) ** 2)          # outer surface at the cap rim (42.62)
X_CAP_TOP = X_RIM - CAP_RECESS                               # 42.32
X_SW_B = X_CAP_TOP - SW_STACK                                # body back face 30.42
SW_FLOOR_Y = SW_Y - SW_BODY / 2                              # 1.3: body rests on the pocket floor
X_SW_POCKET_END = X_SW_B + SW_BODY_H + SW_AX_CLEAR           # 34.42
X_FLANGE_OUT = X_SW_B + SW_STACK - SW_CAP_T + SW_FLANGE_T + FLANGE_AX_CLEAR   # 38.02 (wall lip inner face)

# -- TP4056 USB-C (27.5 x 16.5 PCB, assumed; board + socket 28.5 = slight press fit, user 2026-11-23) ---------
TP_W = 18.5                          # 1 mm air per side
TP_Z0, TP_Z1 = 13.0, 41.5            # pocket length 28.5 (kept)
TP_PCB_Z1 = 40.5                     # PCB zone end; socket nose Z 40.5..41.5
TP_DEPTH = 6.2                       # PCB underside at Y 7.8 (unchanged)
TP_CH = 1.0                          # 45 deg chamfer at the outer PCB-zone corners (min wall >= 1.6)
NOSE_W = 10.0
NOSE_Y0, NOSE_Y1 = H_BASE - TP_DEPTH, 13.0     # 7.8..13.0, lintel Y 13..14 above it
E6_DROP = 1.5                        # E-6: channel under the PCB 1.5 deeper
E6_LEDGE = 2.5                       # stand-off ledge width per side (PCB edge bearing >= 0.5 at 1 mm lateral shift)
WIN_W, WIN_Y0, WIN_Y1 = NOSE_W, 9.0, 13.0      # USB-C window: 9.5 -> 10.0 = nose width (no 0.25 jamb sliver)
WELL = (-15.0, -9.0, 15.0, 21.0)     # X0, X1 (overlaps the pocket edge -9.25), Z0, Z1; depth = TP_DEPTH

# -- IMU / switch trough (Part 5 top, along the HX711 pocket edge facing the battery) --------------------------
TROUGH = (-9.0, BATT_X1, -14.0, -11.0)         # X0, X1, Z0, Z1
TROUGH_D = 3.0

# -- LED-ring bulk capacitor 470 uF radial D6.3 x 11 + 100 nF: assumed (user decision 2026-11-23), verify at fit-up
CAP_D, CAP_L, CAP_CLR = 6.3, 11.0, 0.4
CAP_X1 = BATT_X0 - 1.7               # inner pocket edge: 1.7 wall to the battery pocket
CAP_C100 = (4.0, 4.0, 4.0)           # 100 nF zone at the +Z end: X, Z, depth (assumed MLCC/disc)

# -- Part 4 floor holes (model X, Z) -----------------------------------------------------------------------------
HOLE_A = (-12.0, 18.0, 3.0)          # TP4056 OUT/IN -> ESP32, over the well (was (-11, 26) R4)
HOLE_B = (-12.7, -26.4, 4.0)         # HX711 riser D8, ~15 wires: 0.7 radially inward (was (-13,-27): 1.05 spigot wall)
HOLE_IMU = (23.0, -11.35, 1.75)      # D3.5: 1.6 to the IMU boss (Z -8), lands in battery end region + trough
TIE_HOLES = [(-10.7, -16.0), (-10.7, -20.0)]   # O16 tie anchor beside the pedestal (X -8) at the M5 block, 4 apart
TIE_R = 1.1
LED_NOTCH = (-33.5, 0.0, 4.0, 5.0)   # X, Z, w, h (unchanged)


def u_profile(cy, r, y_top, n=24):
    """Closed U (semicircle of radius r at height cy, straight sides up to y_top) in Right-type sketch coords."""
    pts = [(-r, y_top)]
    for i in range(n + 1):
        a = math.pi + math.pi * i / n             # 180 -> 360 deg: bottom half
        pts.append((r * math.cos(a), cy + r * math.sin(a)))
    pts.append((r, y_top))
    return pts


def rect_pts(x0, x1, z0, z1):
    return [sk_top(x0, z0), sk_top(x1, z0), sk_top(x1, z1), sk_top(x0, z1)]


# =============================================================================================================
# COTS placeholder: 12 x 12 tactile switch + cap, axis +X, body back face at X 0
# =============================================================================================================
def _extrude_dir(b, draw, depth, want):
    """Extrude and keep the direction whose part box extends to `want` (+1 = +X, -1 = -X)."""
    for rev in (False, True):
        draw()
        b.extrude(depth, reverse=rev)
        box = [v * 1000.0 for v in b.doc.GetPartBox(True)]
        if (want > 0 and box[3] > 0.05) or (want < 0 and box[0] < -0.05):
            return rev
        f = b.last_feature("extrusion")
        b.doc.ClearSelection2(True)
        f.Select2(False, 0)
        b.doc.Extension.DeleteSelection2(1)
        b.doc.ForceRebuild3(False)
    raise RuntimeError("extrusion direction not found")


def build_cots(b: Builder):
    name = SWITCH_PART
    print(f"\n=== {name} ===  body {SW_BODY} x {SW_BODY} x {SW_BODY_H}, stack {SW_STACK}, cap D{SW_CAP_D} / flange D{SW_FLANGE_D}")
    b.t("solidworks_new_part")

    def body():
        b.sketch("Right"); b.rect(0, 0, SW_BODY, SW_BODY); b.done()
    rev = _extrude_dir(b, body, SW_BODY_H, +1)
    x_stem = SW_BODY_H
    x_cap = SW_STACK - SW_CAP_T
    for x0, x1, d in ((x_stem, x_cap, SW_STEM_D), (x_cap, x_cap + SW_FLANGE_T, SW_FLANGE_D),
                      (x_cap + SW_FLANGE_T, SW_STACK, SW_CAP_D)):
        pl = b.plane(x0, ref="Right")
        b.sketch(pl); b.circle(0, 0, d / 2); b.done()
        b.extrude(x1 - x0, reverse=rev)
    b.sketch("Right")
    for sz in (-1, 1):
        for sy in (-1, 1):
            b.rect(sz * SW_PIN_PITCH_Z / 2, sy * SW_PIN_PITCH_Y / 2, SW_PIN_W, SW_PIN_W)
    b.done()
    b.extrude(SW_PIN_L, reverse=not rev)
    box = [round(v * 1000.0, 3) for v in b.doc.GetPartBox(True)]
    print(f"   switch box X[{box[0]}, {box[3]}] Y[{box[1]}, {box[4]}] Z[{box[2]}, {box[5]}]")
    if abs(box[3] - SW_STACK) > 0.01 or abs(box[0] + SW_PIN_L) > 0.01:
        raise RuntimeError("switch placeholder has the wrong extent")
    _save_cots(b, name, (0.15, 0.15, 0.15))

    # TP4056 USB-C module envelope: origin = PCB underside centre, socket toward +Z
    name = TP_PART
    print(f"\n=== {name} ===  PCB {TP_PCB_W} x {TP_PCB_L} x {TP_PCB_T}, socket {TP_SOCK_W} wide, top Y+{TP_SOCK_TOP - NOSE_Y0:.1f}")
    b.t("solidworks_new_part")
    b.sketch("Top"); b.rect(*sk_top(0, 0), TP_PCB_W, TP_PCB_L); b.done()
    b.extrude(TP_PCB_T)
    pl = b.plane(TP_PCB_T)
    zc = TP_PCB_L / 2 + TP_SOCK_OVER - TP_SOCK_L / 2
    b.sketch(pl); b.rect(*sk_top(0, zc), TP_SOCK_W, TP_SOCK_L); b.done()
    b.extrude(TP_SOCK_TOP - NOSE_Y0 - TP_PCB_T)
    box = [round(v * 1000.0, 3) for v in b.doc.GetPartBox(True)]
    print(f"   TP4056 box X[{box[0]}, {box[3]}] Y[{box[1]}, {box[4]}] Z[{box[2]}, {box[5]}]")
    if abs(box[1]) > 0.01 or abs(box[4] - (TP_SOCK_TOP - NOSE_Y0)) > 0.01:
        raise RuntimeError("TP4056 placeholder has the wrong height (extrude direction)")
    _save_cots(b, name, (0.10, 0.35, 0.65))


def _save_cots(b, name, rgb):
    target = COTS_DIR / f"{name}.SLDPRT"
    b.appearance(rgb)
    b.hide_reference_geometry()
    if target.exists():
        target.unlink()
    b.t("solidworks_save_document", {"path": str(target)})
    b.t("solidworks_close_document")
    print(f"   [DONE] {target.name}")


# =============================================================================================================
# PART 5 - BASEPLATE (OD 86, H 14)
# =============================================================================================================
def build_part5(b: Builder):
    name = f"{PREFIX}_Part5_Baseplate"
    print(f"\n=== {name} ===")
    print(f"   switch: body back X {X_SW_B:.2f}, cap top X {X_CAP_TOP:.2f} (rim surface {X_RIM:.2f}), floor Y {SW_FLOOR_Y:.2f}, "
          f"pin zone to X {X_SW_B - PIN_ZONE:.2f} -> wall to battery {X_SW_B - PIN_ZONE - BATT_X1:.2f}")
    b.t("solidworks_new_part")
    b.revolve([(0, 0), (42.0, 0), (43.0, 1.0), (43.0, H_BASE), (0, H_BASE), (0, 0)], H_BASE)
    top = b.plane(H_BASE)

    def top_cut(label, draw, depth, vmin, vmax):
        def d():
            b.sketch(top); draw(); b.done()
        print(f"   -- {label}")
        return cut_checked(b, d, depth, vmin, vmax, reverse=True)

    # 1 battery pocket (shifted)
    v = BATT_L * BATT_W * BATT_D
    top_cut("battery pocket", lambda: b.rect(*sk_top(BATT_SHIFT, 0), BATT_L, BATT_W), BATT_D, 0.95 * v, 1.01 * v)
    # 2 TP4056 PCB zone with chamfered outer corners
    hw, c = TP_W / 2, TP_CH
    pcb = [(-hw, TP_Z0), (hw, TP_Z0), (hw, TP_PCB_Z1 - c), (hw - c, TP_PCB_Z1), (-hw + c, TP_PCB_Z1), (-hw, TP_PCB_Z1 - c)]
    v = (TP_W * (TP_PCB_Z1 - TP_Z0) - c * c) * TP_DEPTH
    top_cut("TP4056 PCB zone", lambda: b.poly([sk_top(x, z) for x, z in pcb]), TP_DEPTH, 0.97 * v, 1.01 * v)
    # 3 E-6 channel under the PCB (side ledges stay as stand-offs)
    cw = TP_W - 2 * E6_LEDGE
    v = cw * (TP_PCB_Z1 - TP_Z0) * E6_DROP
    top_cut("E-6 channel", lambda: b.rect(*sk_top(0, (TP_Z0 + TP_PCB_Z1) / 2), cw, TP_PCB_Z1 - TP_Z0),
            TP_DEPTH + E6_DROP, 0.97 * v, 1.02 * v)
    # 4 socket nose below the lintel: sketch at Y 13 (inside material) -> cut_checked picks the direction
    nose_pl = b.plane(NOSE_Y1)
    v = NOSE_W * (TP_Z1 - TP_PCB_Z1) * (NOSE_Y1 - NOSE_Y0)
    def nose():
        b.sketch(nose_pl); b.rect(*sk_top(0, (TP_PCB_Z1 - 0.2 + TP_Z1) / 2), NOSE_W, TP_Z1 - TP_PCB_Z1 + 0.2); b.done()
    print("   -- socket nose")
    cut_checked(b, nose, NOSE_Y1 - NOSE_Y0, 0.95 * v, 1.05 * v, reverse=False)
    # 5 wire well beside the pocket (PCB-zone depth)
    x0, x1, z0, z1 = WELL
    v = (-9.25 - x0) * (z1 - z0) * TP_DEPTH
    top_cut("wire well", lambda: b.rect(*sk_top((x0 + x1) / 2, (z0 + z1) / 2), x1 - x0, z1 - z0), TP_DEPTH, 0.95 * v, 1.06 * v)
    # 6 HX711 pocket (unchanged)
    v = HX_W * HX_L * HX_D
    top_cut("HX711 pocket", lambda: b.rect(*sk_top(0, HX_Z), HX_W, HX_L), HX_D, 0.95 * v, 1.01 * v)
    # 7 battery <-> TP4056 / HX711 channels (unchanged)
    def ch():
        b.rect(*sk_top(0, 12.0), 4.0, 6.0)
        b.rect(*sk_top(0, -12.0), 4.0, 6.0)
    top_cut("battery channels", ch, 3.0, 2 * 4 * 2 * 3 * 0.9, 2 * 4 * 6 * 3)
    # 8 IMU / switch trough from the battery end gap along the HX711 pocket edge
    x0, x1, z0, z1 = TROUGH
    vmax = (x1 - x0) * (z1 - z0) * TROUGH_D
    top_cut("IMU/switch trough", lambda: b.rect(*sk_top((x0 + x1) / 2, (z0 + z1) / 2), x1 - x0, z1 - z0),
            TROUGH_D, 0.3 * vmax, vmax)
    # 9 switch: body pocket (open top), pin-row pockets, wire notches into the battery end gap
    bw = SW_BODY + 2 * SW_CLEAR
    sw_depth = H_BASE - SW_FLOOR_Y
    v = (X_SW_POCKET_END - X_SW_B) * bw * sw_depth
    top_cut("switch body pocket", lambda: b.rect(*sk_top((X_SW_B + X_SW_POCKET_END) / 2, 0), X_SW_POCKET_END - X_SW_B, bw),
            sw_depth, 0.97 * v, 1.01 * v)
    pz0, pz1 = PIN_ZONE_Z
    px0, px1 = X_SW_B - PIN_ZONE, X_SW_B + PIN_ZONE_FWD
    def pins():
        for s in (-1, 1):
            b.rect(*sk_top((px0 + px1) / 2, s * (pz0 + pz1) / 2), px1 - px0, pz1 - pz0)
    v = 2 * (px1 - px0) * (pz1 - pz0) * sw_depth
    top_cut("switch pin zones", pins, sw_depth, 0.6 * v, 1.01 * v)
    zc = (pz0 + pz1) / 2
    def notches():
        for s in (-1, 1):
            b.rect(*sk_top((BATT_X1 - 0.5 + px0 + 0.2) / 2, s * zc), px0 + 0.2 - (BATT_X1 - 0.5), SW_NOTCH_W)
    v = 2 * (px0 - BATT_X1) * SW_NOTCH_W * SW_NOTCH_D
    top_cut("switch wire notches", notches, SW_NOTCH_D, 0.8 * v, 1.6 * v)
    # 10 LED-ring bulk capacitor (lying, axis Z) + 100 nF zone, under the ring feed notch D
    cd, cl = CAP_D + CAP_CLR, CAP_L + CAP_CLR
    cx = CAP_X1 - cd / 2
    v = cd * cl * cd
    top_cut("ring capacitor pocket", lambda: b.rect(*sk_top(cx, 0), cd, cl), cd, 0.97 * v, 1.01 * v)
    qx, qz, qd = CAP_C100
    v = qx * qz * qd
    top_cut("100 nF zone", lambda: b.rect(*sk_top(CAP_X1 - qx / 2 - 0.5, cl / 2 + qz / 2 - 0.2), qx, qz + 0.2), qd,
            0.9 * v, 1.1 * v)

    # 11 underside: Qi coil pocket and screw head recesses (non-slip groove removed)
    b.sketch("Top"); b.circle(0, 0, 24.5); b.done()
    b.cut(1.5)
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

    # 12 USB-C window (+Z wall), unchanged
    front_out = b.plane(46.0, ref="Front")
    b.sketch(front_out); b.rect(0.0, (WIN_Y0 + WIN_Y1) / 2, WIN_W, WIN_Y1 - WIN_Y0); b.done()
    b.cut(7.0, reverse=True)
    # 13 cap hole: U-slot D11.8 open to the top, from outside to the wall lip
    right_out = b.plane(46.0, ref="Right")
    r = CAP_HOLE_D / 2
    v = (math.pi * r * r / 2 + CAP_HOLE_D * (H_BASE - SW_Y)) * (R_OUT - X_FLANGE_OUT)
    def caphole():
        b.sketch(right_out); b.poly(u_profile(SW_Y, r, H_BASE + 0.5)); b.done()
    print("   -- cap U-slot")
    cut_checked(b, caphole, 46.0 - X_FLANGE_OUT, 0.75 * v, 1.05 * v, reverse=True)
    # 14 flange pocket D13.4 (U, open top) from the body pocket end to the wall lip; sketch inside material
    rf = SW_FLANGE_D / 2 + SW_CLEAR
    fl_pl = b.plane(X_SW_POCKET_END, ref="Right")
    L = X_FLANGE_OUT - X_SW_POCKET_END
    v = (math.pi * rf * rf / 2 + 2 * rf * (H_BASE - SW_Y)) * L
    def flange():
        b.sketch(fl_pl); b.poly(u_profile(SW_Y, rf, H_BASE + 0.5)); b.done()
    print("   -- flange pocket")
    cut_checked(b, flange, L, 0.9 * v, 1.02 * v, reverse=True)

    print(f"   [flag] floors < 1.6 (non-structural): switch body {SW_FLOOR_Y:.2f}, flange pocket {SW_Y - rf:.2f}, "
          f"cap slot {SW_Y - r:.2f}")
    b.save_part(name, ["ISOMETRIC", "TOP", "BOTTOM"], rgb=(0.50, 0.53, 0.58))


# =============================================================================================================
# PART 4 - MID-CHASSIS (local Y = assembly Y - 14); v4.1 geometry + new floor holes
# =============================================================================================================
def build_part4(b: Builder):
    name = f"{PREFIX}_Part4_MidChassis"
    print(f"\n=== {name} ===")
    b.t("solidworks_new_part")
    land_r = 35.0 + FLANGE_LAND
    b.revolve([
        (0, 0), (35.0, 0),
        (35.0, SPIGOT_H), (land_r, SPIGOT_H),
        (39.5, SPIGOT_H + 39.5 - land_r),
        (39.5, 24.0), (36.5, 24.0),
        (36.5, SPIGOT_H + 2.0), (33.0, SPIGOT_H + 2.0),
        (33.0, 2.0), (0, 2.0), (0, 0),
    ], 24.0)
    floor = b.plane(2.0)
    rim = b.plane(24.0)
    leg_top = b.plane(KEY_Y1 + KEY_GAP_UP - Y_P4)
    imu_top = b.plane(5.0)

    b.sketch(floor); b.rect(*sk_top(0, -23.5), 16.0, 21.0); b.done()
    b.extrude(LC_BOTTOM_LOCAL - 2.0)
    b.sketch("Top"); b.circle(*sk_top(0, -20.0), 2.75); b.done()
    b.cut(LC_BOTTOM_LOCAL)
    b.sketch("Top"); b.circle(*sk_top(0, -20.0), 5.0); b.done()
    b.cut(5.0)
    b.sketch(floor); b.rect(*sk_top(0, 26.0), 10.0, 12.0); b.done()
    b.extrude(LC_BOTTOM_LOCAL - OVERLOAD_GAP - 2.0)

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

    b.sketch(floor); b.rect(*sk_top(20.5, 0), 21.0, 16.0); b.done()
    b.extrude(3.0)
    b.sketch(imu_top)
    for x in (13.0, 28.0):
        b.circle(*sk_top(x, 5.5), 1.0)
    b.done()
    b.extrude(3.0)
    b.sketch(floor); b.rect(*sk_top(-19.0, -1.5), 18.5, 23.0); b.done()
    b.cut(1.0, reverse=True)

    # v4.4 floor holes: A (moved, D6), B (kept), IMU (new D3.5), O16 tie anchor (new 2 x D2.2)
    holes = [HOLE_A, HOLE_B, HOLE_IMU] + [(x, z, TIE_R) for x, z in TIE_HOLES]
    def draw_holes():
        b.sketch("Top")
        for x, z, rr in holes:
            b.circle(*sk_top(x, z), rr)
        b.done()
    v = sum(math.pi * rr * rr * 2.0 for _, _, rr in holes)
    print("   -- floor wire holes")
    cut_checked(b, draw_holes, 2.0, 0.97 * v, 1.03 * v, reverse=False)
    lx, lz, lw, lh = LED_NOTCH
    b.sketch("Top"); b.rect(*sk_top(lx, lz), lw, lh); b.done()
    b.cut(3.0)

    window_top = b.plane(LC_BOTTOM_LOCAL + LC_H + 0.1)
    b.sketch(window_top); b.rect(*sk_top(0, -37.25), 13.2, 7.5); b.done()
    b.cut(LC_H + 0.1)
    b.sketch(rim); b.rect(*sk_top(4.15, 37.0), 25.3, 10.0); b.done()
    b.cut(24.0 - (LC_BOTTOM_LOCAL - 1.0), reverse=True)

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


# =============================================================================================================
# Hole-overlap check (parameter based): every Part 4 floor opening, projected down, vs the Part 5 cavities at Y 13.9
# =============================================================================================================
def part5_cavities():
    hw = TP_W / 2
    cd, cl = CAP_D + CAP_CLR, CAP_L + CAP_CLR
    rects = [
        (BATT_X0, BATT_X1, -BATT_W / 2, BATT_W / 2),
        (-hw, hw, TP_Z0, TP_PCB_Z1),
        (WELL[0], WELL[1], WELL[2], WELL[3]),
        (-HX_W / 2, HX_W / 2, HX_Z - HX_L / 2, HX_Z + HX_L / 2),
        (-2, 2, 9, 15), (-2, 2, -15, -9),
        TROUGH,
        (CAP_X1 - cd, CAP_X1, -cl / 2, cl / 2),
    ]
    return rects


def hole_overlap(b=None):
    rects = part5_cavities()
    shapes = [("A D6 (TP4056 -> ESP32)", "c", HOLE_A), ("B D8 (HX711 riser)", "c", HOLE_B),
              ("IMU D3.5", "c", HOLE_IMU)] + [(f"tie D2.2 #{i + 1}", "c", (x, z, TIE_R)) for i, (x, z) in enumerate(TIE_HOLES)]
    shapes += [("M5 head counterbore D10", "c", (0.0, -20.0, 5.0)), ("LED notch D", "r", LED_NOTCH)]
    print("\n=== hole-overlap check: Part 4 floor openings projected onto Part 5 cavities (Y 13.9) ===")
    ok_all = True
    step = 0.05
    for label, kind, s in shapes:
        if kind == "c":
            x, z, r = s
            box = (x - r, x + r, z - r, z + r)
            inside = lambda px, pz: (px - x) ** 2 + (pz - z) ** 2 <= r * r
        else:
            x, z, w, h = s
            box = (x - w / 2, x + w / 2, z - h / 2, z + h / 2)
            inside = lambda px, pz: True
        n = hit = 0
        px = box[0] + step / 2
        while px < box[1]:
            pz = box[2] + step / 2
            while pz < box[3]:
                if inside(px, pz):
                    n += 1
                    if any(r0 <= px <= r1 and q0 <= pz <= q1 for r0, r1, q0, q1 in rects):
                        hit += 1
                pz += step
            px += step
        frac = hit / n
        ok = frac >= 0.90
        ok_all &= ok
        print(f"   {label:28s} at ({s[0]:6.2f}, {s[1]:6.2f}): {100 * frac:5.1f} % over a cavity  {'OK' if ok else 'FAIL'}")
    # clearances that the brief asks for
    def cdist(c1, c2):
        return math.hypot(c1[0] - c2[0], c1[1] - c2[1])
    print(f"   hole A -> insert boss (-21.6, 20.9) R4.5: {cdist(HOLE_A, (-21.6, 20.9)) - 4.5 - HOLE_A[2]:.2f}; "
          f"-> load-cell side X -6.35: {-6.35 - (HOLE_A[0] + HOLE_A[2]):.2f}")
    print(f"   IMU hole -> IMU boss edge Z -8: {-8.0 - (HOLE_IMU[1] + HOLE_IMU[2]):.2f}; -> battery pocket end X {BATT_X1}: "
          f"{BATT_X1 - (HOLE_IMU[0] + HOLE_IMU[2]):.2f}; -> trough edge Z {TROUGH[2]}: {(HOLE_IMU[1] - HOLE_IMU[2]) - TROUGH[2]:.2f}")
    for x, z in TIE_HOLES:
        print(f"   tie ({x}, {z}) -> pedestal X -8: {-8.0 - (x + TIE_R):.2f}; -> hole B: {cdist((x, z), HOLE_B) - TIE_R - HOLE_B[2]:.2f}")
    print(f"   hole-overlap result: {'ALL OK' if ok_all else 'FAILURES'}")
    return ok_all


# =============================================================================================================
# ASSEMBLY + MEASURE (v4.3E code with the v4.4 Part 4 / Part 5)
# =============================================================================================================
def build_assembly(b: Builder):
    comps = [
        (CAD_DIR / f"{PREFIX}_Part5_Baseplate.SLDPRT", 0, 0, 0, False),
        (COTS_DIR / "COTS_WS2812B_Ring_86x72.SLDPRT", 0, Y_LED, 0, True),
        (DIFFUSER, 0, Y_DIFF, 0, True),
        (CAD_DIR / f"{PREFIX}_Part4_MidChassis.SLDPRT", 0, Y_P4, 0, True),
        (COTS_DIR / "COTS_LoadCell_VLT-LCS002.SLDPRT", 0, v4.Y_LC, 0, False),
        (CAD_DIR / f"{e.PREFIX}_Part1_Cradle.SLDPRT", 0, 0, 0, True),
        (CAD_DIR / f"{e.sleeve_name(e.TUMBLER_OD)}.SLDPRT", 0, F, 0, True),
        (COTS_DIR / "COTS_LiPo_TW102050.SLDPRT", BATT_SHIFT, H_BASE - BATT_D, 0, False),
        (COTS_DIR / f"{TP_PART}.SLDPRT", 0, NOSE_Y0, TP_Z0 + TP_PCB_L / 2, False),
        (COTS_DIR / "COTS_HX711_35x22.SLDPRT", 0, H_BASE - HX_D, HX_Z, False),
        (COTS_DIR / "COTS_Qi_Receiver_Coil.SLDPRT", 0, 0.3, 0, False),
        (COTS_DIR / "COTS_ESP32_C3_SuperMini.SLDPRT", -19.0, Y_P4 + 1.0, -1.5, False),
        (COTS_DIR / "COTS_MPU6050_GY521_Box.SLDPRT", 20.5, Y_P4 + 5.0, 0, False),
        (COTS_DIR / f"{SWITCH_PART}.SLDPRT", X_SW_B, SW_Y, 0, False),
    ]
    assemble(b, f"{PREFIX}_Master_Assembly", comps)


def measure(b: Builder):
    """v4.3E gap probe, with the v4.4 Part 4 as the Part 4 component."""
    saved = (e.PREFIX,)
    try:
        path = CAD_DIR / f"{PREFIX}_Master_Assembly.SLDASM"
        print(f"\n=== measure {path.name} ===")
        print("  ", b.t("solidworks_open_document", {"path": str(path)}))
        asm = b.doc
        asm.ForceRebuild3(True)
        comps = list(asm.GetComponents(True))

        def comp(stem):
            return next(c for c in comps if c.Name2.startswith(stem))

        cell, p4 = comp("COTS_LoadCell_VLT-LCS002"), comp(f"{PREFIX}_Part4")
        p1, sl = comp(f"{saved[0]}_Part1_"), comp(f"{saved[0]}_Sleeve")
        ybox = [vv * 1000.0 for vv in P(cell.GetBodies2(0)[0], "GetBodyBox")]
        to_asm = abs(ybox[1]) < 1.0
        rows = []
        cell_bot = min(_flat_faces(cell, False, (-1, 1), (24, 28), (15, 30), to_asm))
        stop_top = max(_flat_faces(p4, True, (-1, 1), (24, 28), (15, cell_bot), to_asm))
        rows.append(("Overload stop (down): cell underside - Part 4 stop", cell_bot, stop_top, OVERLOAD_GAP))
        key_top = max(_flat_faces(p1, True, (38.7, 40.3), (-1, 1), (25, 36), to_asm))
        key_bot = min(_flat_faces(p1, False, (38.7, 40.3), (-1, 1), (25, 36), to_asm))
        ceil = min(y for y in _flat_faces(p4, False, (38.7, 40.3), (-1, 1), (25, 36), to_asm) if y > key_top - 1e-6)
        flo = max(y for y in _flat_faces(p4, True, (38.7, 40.3), (-1, 1), (20, 36), to_asm) if y < key_bot + 1e-6)
        rows.append(("Lift-off stop (up): leg ceiling - key top", ceil, key_top, KEY_GAP_UP))
        rows.append(("Key bottom - leg floor (down)", key_bot, flo, KEY_GAP_DOWN))
        cr_under = min(_flat_faces(p1, False, (37.0, 38.0), (-0.3, 0.3), (35, 45), to_asm))
        rimy = max(_flat_faces(p4, True, (37.0, 38.0), (-0.3, 0.3), (30, cr_under), to_asm))
        rows.append(("Cradle floor underside - Part 4 rim", cr_under, rimy, 1.0))
        print(f"\n   {'gap':52s} {'upper Y':>8s} {'lower Y':>8s} {'gap':>7s} {'design':>7s}")
        for label, hi, lo, d in rows:
            g = hi - lo
            print(f"   {label:52s} {hi:8.3f} {lo:8.3f} {g:7.3f} {d:7.3f}  {'OK' if abs(g - d) < 0.005 else 'CHECK'}")
        print("\n   Interference check (re-run on the saved assembly):")
        print("   ", b.t("solidworks_check_interference"))
        b.app.CloseDoc(P(asm, "GetTitle"))
    finally:
        pass


STEPS = {"cots": build_cots, "part5": build_part5, "part4": build_part4, "asm": build_assembly, "measure": measure,
         "holes": hole_overlap}


def main():
    wanted = [s.lower() for s in sys.argv[1:]] or list(STEPS)
    EXPORTS.mkdir(parents=True, exist_ok=True)
    log = open(LOG, "a", encoding="utf-8")
    sys.stdout = Tee(sys.__stdout__, log)
    print(f"\n##### {PREFIX} build {datetime.datetime.now():%Y-%m-%d %H:%M} steps={wanted}")
    try:
        if wanted == ["holes"]:
            hole_overlap()
            return
        server = SolidWorksMCPServer()
        if not server.connection.connect():
            sys.exit("[!] SolidWorks connection failed")
        server.connection.app.Visible = True
        server.connection.app.CloseAllDocuments(True)
        b = Builder(server, EXPORTS, INSP)
        for step in wanted:
            STEPS[step](b)
        print("\nOutputs: mechanical/cad_models (SLDPRT/SLDASM), exports/v4.4 (STEP/STL), exports/v4.4/inspection (PNG)")
    finally:
        sys.stdout = sys.__stdout__
        log.close()


if __name__ == "__main__":
    main()
