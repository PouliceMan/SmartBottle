r"""
build_iris86.py — parametric SolidWorks model of the Ø86 flex-stick iris sub-assembly (proposal, 2026-11-03).

Each part is a feature tree of fully defined sketches (true arcs, lines, circles and an equation-driven cam curve) whose
dimensions are linked to the part's global variables (Tools > Equations). Change a global, rebuild, and the part follows.
Parts are modelled in assembly coordinates (model Y = height above the table); stick/bridge/pin 0 has its mid-axis on +X.

Usage (SolidWorks MCP venv, short working dir):
  cd %TEMP% && "C:\Users\poulv\AppData\Local\SolidWorksMCP\venv\Scripts\python.exe" <this file> [stick] [bridge] [pin]
        [plate] [crown] [cradle] [asm]          (no args = everything)
Outputs: ./parts/*.SLDPRT + .STEP, ./iris86_open.SLDASM, ./iris86_closed.SLDASM, ./build_log.txt
"""
import json
import math
import os
import shutil
import sys
from pathlib import Path

import win32com.client

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from swkit import Part, P, MM, restore_prefs  # noqa: E402

PARTS = HERE / "parts"
PARTS.mkdir(exist_ok=True)
MECH = HERE.parents[2]
CRADLE_SRC = MECH / "cad_models" / "SmartBottle_v4.3E_Part1_Cradle.SLDPRT"   # read only: a scratch copy is opened

# ---------------------------------------------------------------- global parameters (mm / deg), shared by all parts
G = dict(
    # stick (from ../flex_iris_v5_model.py: rho solved so the foot-centre inner face is LIFT 1.2 further out)
    d_tool=140.0,          # outer diameter of annular trim/cut tool sketches
    rm0=37.5, rho=48.06469, H=2.2, a_end=31.04904, stick_h=28.0, pad_lo=15.0, pad_hi=27.0, relief=0.5,
    base_ch=1.5, flare=1.3, r_trim=41.0,
    # feet: rectangles aligned with the slide direction (mid-axis)
    fx=4.4, fy=5.0, fcx=33.26, fcy=19.97, d_pilot=1.6, l_pilot=6.0,
    # stack
    z_pt=52.5, t_plate=2.5, play=0.1, pocket=1.4, t_bridge=3.0, z_crown=43.0, t_floor=2.5, lift=1.2, z_rim=81.0,
    # bridge
    rb_in=27.5, rb_out=37.0, a_bridge=36.5, tab_wall=1.7, rb_trim=41.0, wedge=4.8, d_csk=3.8, d_m2=2.2,
    r_pin0=31.5, d_pin=3.0, d_pin_hole=2.95, l_pin_hole=2.5, pocket_clr=0.1, pin_clr=0.3, a_csk=90.0,
    # plate
    r_plate=41.2, slot_clr=0.2, u_max=4.2, r_post=17.0, d_post_hole=5.2, d_boss=8.0, af_hex=13.2, t_hex=1.6,
    d_m3=3.4, d_cbore=6.2, h_head=2.4, cbore_clr=0.2, d_hub_boss=20.0,   # pan-head M3: head 5.6 x 2.4 (ISO 7045, assumed - check the screw bought)
    # crown
    r_env=43.0, r_wall_in=41.4, r_bore=8.3, w_cam=3.3, a_cam=70.0, w_win=5.6, r_t0=37.0, r_t1=41.4, h_tooth=0.75,
    n_k=0.95, a_flank=45.0, r_w0=36.0, r_w1=42.4, n_teeth=120, n_flute=48, d_flute=1.2, z_flute0=58.0, z_flute1=80.0,
    # cradle v5: printable face gear on the flat cup floor, hub, hex spigot, posts, M3 pilot (print-ready revision 2026-11-04)
    z_cup=42.0, r_c0=37.1, r_c1=41.3, d_hub=16.0, af_spigot=13.0, h_spigot=1.5, d_post=5.0, d_pilot_m3=2.5, z_pilot=39.6,
    z_m4=35.0, d_m4_access=8.1, z_tool=90.0,
)
STICK_MIDS = [0.0, 90.0, 180.0, 270.0]
POST_ANG = [90.0, 210.0, 330.0]   # plan angles; 270 would hit the M4 counterbore at model Z+20 (plan -Y)

LOG = []


def log(s):
    print(s, flush=True)
    LOG.append(s)


def report(p, label):
    r = p.rebuild_check()
    log(f"[{label}] bodies {r['bodies']}, volume {r['volume']:.0f} mm^3, rebuild errors {r['errors'] or 'none'}")
    log(f"[{label}] faces: {r['surfaces']}")
    log(f"[{label}] dimensions linked to globals: {r['links']}; numeric (not linked): {len(r['unlinked'])} "
        f"{r['unlinked'][:12]}")
    for line in p.log:
        if "status" in line:
            log(f"[{label}] {line}")
    return r


def E(*pairs):
    """expression table helper: E(('"a"+"b"', value), ...)"""
    return list(pairs)


# ---------------------------------------------------------------- stick
def build_stick(app):
    p = Part(app, "iris86_stick", G)
    g = G
    X = lambda d: g["rm0"] + d                       # profile X of a face offset d from the stick middle's inner face
    Y = lambda z: g["z_pt"] + z
    prof = [(X(g["relief"] - g["base_ch"]), Y(0)), (X(g["H"] + g["flare"]), Y(0)), (X(g["H"]), Y(g["pad_lo"])),
            (X(g["H"]), Y(g["stick_h"])), (X(g["relief"]), Y(g["stick_h"])), (X(g["relief"]), Y(g["stick_h"] - g["relief"])),
            (X(0), Y(g["pad_hi"])), (X(0), Y(g["pad_lo"])), (X(g["relief"]), Y(g["pad_lo"] - g["relief"])),
            (X(g["relief"]), Y(g["base_ch"]))]
    c = g["rm0"] - g["rho"]
    p.set_expr(E(('"rm0"+"relief"-"base_ch"', X(g["relief"] - g["base_ch"])), ('"rm0"+"H"+"flare"', X(g["H"] + g["flare"])),
                 ('"rm0"+"H"', X(g["H"])), ('"rm0"+"relief"', X(g["relief"])), ('"rm0"', X(0)),
                 ('"rho"-"rm0"', -c), ('"z_pt"', Y(0)), ('"z_pt"+"pad_lo"', Y(g["pad_lo"])),
                 ('"z_pt"+"stick_h"', Y(g["stick_h"])), ('"z_pt"+"stick_h"-"relief"', Y(g["stick_h"] - g["relief"])),
                 ('"z_pt"+"pad_hi"', Y(g["pad_hi"])), ('"z_pt"+"pad_lo"-"relief"', Y(g["pad_lo"] - g["relief"])),
                 ('"z_pt"+"base_ch"', Y(g["base_ch"])), ('"H"+"flare"', g["H"] + g["flare"]), ('"H"', g["H"]),
                 ('"relief"', g["relief"]), ('"stick_h"', g["stick_h"]), ('"pad_lo"', g["pad_lo"]),
                 ('"pad_hi"-"pad_lo"', g["pad_hi"] - g["pad_lo"]), ('"base_ch"', g["base_ch"]),
                 ('"flare"', g["flare"]), ('"base_ch"-"relief"', g["base_ch"] - g["relief"]),
                 # horizontal dimensions from the revolve axis (stick arc centre)
                 ('"rho"+"relief"-"base_ch"', g["rho"] + g["relief"] - g["base_ch"]), ('"rho"', g["rho"]),
                 ('"rho"+"relief"', g["rho"] + g["relief"]), ('"rho"+"H"', g["rho"] + g["H"]),
                 ('"rho"+"H"+"flare"', g["rho"] + g["H"] + g["flare"]),
                 ('"pad_lo"-"base_ch"-"relief"', g["pad_lo"] - g["base_ch"] - g["relief"]),
                 ('"pad_hi"-"pad_lo"+"relief"*2', g["pad_hi"] - g["pad_lo"] + 2 * g["relief"])))
    # 1. wall: profile revolved about the stick's own arc centre (vertical axis at X = rm0 - rho)
    p.sketch("Front Plane", "SK_stick_profile")
    p.centerline((c, Y(0)), (c, Y(g["stick_h"])))           # axis ends level with the profile bottom and top
    p.poly(prof)
    p.end_sketch()
    p.link_sketch("SK_stick_profile", [])
    p.revolve("SK_stick_profile", "Wall", angle=2 * g["a_end"], midplane=True, angle_expr='"a_end"*2')
    # 2. foot (rectangle along the slide direction), pilot hole, mirrored to the other end
    zf = g["z_pt"] - g["t_plate"] - g["play"] - g["pocket"]
    p.set_expr(E(('"z_pt"-"t_plate"-"play"-"pocket"', zf), ('"fcx"-"fx"/2', g["fcx"] - g["fx"] / 2),
                 ('"fcx"+"fx"/2', g["fcx"] + g["fx"] / 2), ('"fcy"-"fy"/2', g["fcy"] - g["fy"] / 2),
                 ('"fcy"+"fy"/2', g["fcy"] + g["fy"] / 2), ('"fx"', g["fx"]), ('"fy"', g["fy"]), ('"fcx"', g["fcx"]),
                 ('"fcy"', g["fcy"]), ('"d_pilot"', g["d_pilot"]), ('"d_pilot"/2', g["d_pilot"] / 2)))
    pl = p.plane_y(zf, "PL_foot_bottom")
    p.sketch(pl, "SK_foot", zf)
    p.rect(g["fcx"] - g["fx"] / 2, g["fcy"] - g["fy"] / 2, g["fcx"] + g["fx"] / 2, g["fcy"] + g["fy"] / 2)
    p.dim_xy((g["fcx"] - g["fx"] / 2, g["fcy"] - g["fy"] / 2), '"fcx"-"fx"/2', '"fcy"-"fy"/2')
    p.end_sketch()
    p.link_sketch("SK_foot", [])
    p.extrude("SK_foot", g["z_pt"] - zf, "Foot", depth_expr='"t_plate"+"play"+"pocket"')
    p.sketch(pl, "SK_pilot", zf)
    p.circle((g["fcx"], g["fcy"]), g["d_pilot"] / 2)
    p.dim_xy((g["fcx"], g["fcy"]), '"fcx"', '"fcy"')
    p.end_sketch()
    p.link_sketch("SK_pilot", [])
    p.cut("SK_pilot", "Pilot_M2", depth=g["l_pilot"], down=False, depth_expr='"l_pilot"')
    p.mirror(["Foot", "Pilot_M2"], "Front Plane", "Foot_mirror")
    # 3. trim the outer end corners and feet to r_trim (clearance to the crown wall)
    p.set_expr(E(('"r_trim"*2', 2 * g["r_trim"]), ('"r_trim"', g["r_trim"]), ('"d_tool"', g["d_tool"])))
    p.sketch("Top Plane", "SK_trim")
    p.circle((0, 0), g["r_trim"])
    p.circle((0, 0), g["d_tool"] / 2)
    p.end_sketch()
    p.link_sketch("SK_trim", [])
    p.cut("SK_trim", "Trim_R41", through_both=True)
    r = report(p, "stick")
    log(f"[stick] save: {p.save(PARTS, (0.11, 0.62, 0.46))}")
    p.close()
    return r


def V(expr):
    """evaluate an expression written in SolidWorks equation syntax against G (for the link tables)"""
    py = expr.replace('"', "")
    env = {k: v for k, v in G.items()}
    env.update(cos=lambda a: math.cos(math.radians(a)), sin=lambda a: math.sin(math.radians(a)), sqrt=math.sqrt)
    return eval(py, {"__builtins__": {}}, env)


def X(*exprs):
    """expression table from SolidWorks expressions, values computed from G"""
    return [(e, V(e)) for e in exprs]


Z_BR = '"z_pt"-"t_plate"-"play"-"t_bridge"'          # bridge underside
Z_BRT = '"z_pt"-"t_plate"-"play"'                     # bridge top


# ---------------------------------------------------------------- bridge (one per stick, screwed to both feet)
def build_bridge(app):
    p = Part(app, "iris86_bridge", G)
    zb = V(Z_BR)
    p.set_expr(X(Z_BR, Z_BRT, '"rb_in"', '"rb_out"', '"a_bridge"*2', '"a_bridge"', '90-"a_bridge"',
                 '"rb_out"*cos("a_bridge")', '"rb_out"*sin("a_bridge")', '"rb_in"*cos("a_bridge")',
                 '"rb_in"*sin("a_bridge")', '"rb_out"-"rb_in"', '"t_bridge"',
                 '"fcx"-"fx"/2-"tab_wall"', '"fcx"+"fx"/2+"tab_wall"', '"fcy"-"fy"/2-"tab_wall"', '"fcy"+"fy"/2+"tab_wall"',
                 '"fx"+"tab_wall"*2', '"fy"+"tab_wall"*2',
                 '"fcx"-"fx"/2-"pocket_clr"', '"fcx"+"fx"/2+"pocket_clr"', '"fcy"-"fy"/2-"pocket_clr"',
                 '"fcy"+"fy"/2+"pocket_clr"', '"fx"+"pocket_clr"*2', '"fy"+"pocket_clr"*2', '"pocket"',
                 '"fcx"', '"fcy"', '"d_m2"', '"d_m2"/2', '"r_pin0"', '"d_pin_hole"', '"l_pin_hole"',
                 '"rb_trim"*2', '"d_tool"'))
    pl = p.plane_y(zb, "PL_bridge_bottom")
    plt = p.plane_y(V(Z_BRT), "PL_bridge_top")
    # 1. band between two arcs about the iris axis
    p.sketch(pl, "SK_band", zb)
    p.ring_band((0, 0), G["rb_in"], G["rb_out"], -G["a_bridge"], G["a_bridge"])
    p.end_sketch()
    p.link_sketch("SK_band", [])
    p.extrude("SK_band", G["t_bridge"], "Band", depth_expr='"t_bridge"')
    # 2. tab under the foot, pocket for the foot, countersunk M2 hole
    p.sketch(pl, "SK_tab", zb)
    tw, pc = G["tab_wall"], G["pocket_clr"]
    p.rect(G["fcx"] - G["fx"] / 2 - tw, G["fcy"] - G["fy"] / 2 - tw, G["fcx"] + G["fx"] / 2 + tw, G["fcy"] + G["fy"] / 2 + tw)
    p.dim_xy((G["fcx"] - G["fx"] / 2 - tw, G["fcy"] - G["fy"] / 2 - tw), '"fcx"-"fx"/2-"tab_wall"',
             '"fcy"-"fy"/2-"tab_wall"')
    p.end_sketch()
    p.link_sketch("SK_tab", [])
    p.extrude("SK_tab", G["t_bridge"], "Tab", depth_expr='"t_bridge"')
    p.sketch(plt, "SK_pocket", V(Z_BRT))
    p.rect(G["fcx"] - G["fx"] / 2 - pc, G["fcy"] - G["fy"] / 2 - pc, G["fcx"] + G["fx"] / 2 + pc, G["fcy"] + G["fy"] / 2 + pc)
    p.dim_xy((G["fcx"] - G["fx"] / 2 - pc, G["fcy"] - G["fy"] / 2 - pc), '"fcx"-"fx"/2-"pocket_clr"',
             '"fcy"-"fy"/2-"pocket_clr"')
    p.end_sketch()
    p.link_sketch("SK_pocket", [])
    p.cut("SK_pocket", "Pocket", depth=G["pocket"], down=True, depth_expr='"pocket"')
    p.sketch(pl, "SK_m2", zb)
    p.circle((G["fcx"], G["fcy"]), G["d_m2"] / 2)
    p.dim_xy((G["fcx"], G["fcy"]), '"fcx"', '"fcy"')
    p.end_sketch()
    p.link_sketch("SK_m2", [])
    p.cut("SK_m2", "Hole_M2", depth=G["t_bridge"], down=False, depth_expr='"t_bridge"')
    p.chamfer_edge_at((G["fcx"] + G["d_m2"] / 2, zb, -G["fcy"]), (G["d_csk"] - G["d_m2"]) / 2, "Csk_M2")
    p.eq.Add2(-1, '"D1@Csk_M2" = ("d_csk"-"d_m2")/2', True)
    p.eq.Add2(-1, '"D2@Csk_M2" = "a_csk"/2', True)
    p.links += 2
    p.mirror(["Tab", "Pocket", "Hole_M2", "Csk_M2"], "Front Plane", "Tab_mirror")
    # 3. outer trim (clearance to the crown wall) and the press hole for the cam pin
    p.sketch("Top Plane", "SK_trim")
    p.circle((0, 0), G["rb_trim"])
    p.circle((0, 0), G["d_tool"] / 2)
    p.end_sketch()
    p.link_sketch("SK_trim", [])
    p.cut("SK_trim", "Trim_R40_6", through_both=True)
    p.sketch(pl, "SK_pin_hole", zb)
    p.circle((G["r_pin0"], 0), G["d_pin_hole"] / 2)
    p.dim_xy((G["r_pin0"], 0), '"r_pin0"', None)
    p.end_sketch()
    p.link_sketch("SK_pin_hole", [])
    p.cut("SK_pin_hole", "Pin_hole", depth=G["l_pin_hole"], down=False, depth_expr='"l_pin_hole"')
    r = report(p, "bridge")
    log(f"[bridge] bbox {p.bbox()}")
    log(f"[bridge] save: {p.save(PARTS, (0.85, 0.6, 0.15))}")
    p.close()
    return r


# ---------------------------------------------------------------- cam pin (Ø3 steel dowel or printed, pressed into the bridge)
def build_pin(app):
    p = Part(app, "iris86_pin", G)
    tip = '"z_crown"+"pin_clr"'
    length = f'{Z_BR}+"l_pin_hole"-"z_crown"-"pin_clr"'
    p.set_expr(X(tip, '"r_pin0"', '"d_pin"', '"d_pin"/2'))
    pl = p.plane_y(V(tip), "PL_pin_tip")
    p.sketch(pl, "SK_pin", V(tip))
    p.circle((G["r_pin0"], 0), G["d_pin"] / 2)
    p.dim_xy((G["r_pin0"], 0), '"r_pin0"', None)
    p.end_sketch()
    p.link_sketch("SK_pin", [])
    p.extrude("SK_pin", V(length), "Pin", depth_expr=length)
    r = report(p, "pin")
    log(f"[pin] bbox {p.bbox()}")
    log(f"[pin] save: {p.save(PARTS, (0.7, 0.7, 0.72))}")
    p.close()
    return r


# ---------------------------------------------------------------- guide plate (rests on the hub; sticks above, bridges below)
def build_plate(app):
    p = Part(app, "iris86_plate", G)
    zp = '"z_pt"-"t_plate"'
    boss = '"z_pt"-"t_plate"-"z_crown"-"t_floor"-"lift"'
    sx0 = '"fcx"-"fx"/2-"u_max"-"slot_clr"'
    sy0 = '"fcy"-"fy"/2-"slot_clr"'
    p.set_expr(X(zp, '"z_pt"', '"r_plate"*2', '"r_plate"', sx0, sy0, '"fx"+"u_max"+"slot_clr"*2', '"fy"+"slot_clr"*2',
                 '"r_post"', '"d_boss"', '"d_post_hole"', '"af_hex"/2', '"af_hex"/sqrt(3)/2', '"af_hex"/sqrt(3)',
                 '"af_hex"', '"d_m3"/2', '"d_cbore"/2', '"d_m3"', '"d_cbore"', '"t_plate"', '"d_hub_boss"',
                 '"z_pt"-"h_head"-"cbore_clr"', '"h_head"+"cbore_clr"', f'{boss}', '"z_crown"+"t_floor"+"lift"',
                 f'"t_plate"+{boss}', '("d_cbore"-"d_m3")/2', '"z_pt"-"t_plate"-"z_crown"-"t_floor"-"lift"+"t_plate"'))
    zb = V(zp)
    pl = p.plane_y(zb, "PL_plate_bottom")
    p.sketch(pl, "SK_disc", zb)
    p.circle((0, 0), G["r_plate"])
    p.end_sketch()
    p.link_sketch("SK_disc", [])
    p.extrude("SK_disc", G["t_plate"], "Disc", depth_expr='"t_plate"')
    # foot slots: foot outline swept by the stroke u_max toward the centre, plus clearance; 2 per stick, x4
    p.sketch(pl, "SK_slot", zb)
    x0, y0 = V(sx0), V(sy0)
    p.rect(x0, y0, x0 + V('"fx"+"u_max"+"slot_clr"*2'), y0 + V('"fy"+"slot_clr"*2'))
    p.dim_xy((x0, y0), sx0, sy0)
    p.end_sketch()
    p.link_sketch("SK_slot", [])
    p.cut("SK_slot", "Slot", through_both=True)
    p.mirror(["Slot"], "Front Plane", "Slot_mirror")
    p.circ_pattern(["Slot", "Slot_mirror"], 4, "Slot_pattern")
    # post bosses (crown up-stop when lifted) with post holes, x3 from the post at 90 deg (plan +Y = model -Z, clear of the M4 counterbores at model +Z)
    p.sketch(pl, "SK_boss", zb)
    p.circle((0, G["r_post"]), G["d_boss"] / 2)
    p.dim_xy((0, G["r_post"]), None, '"r_post"')
    p.end_sketch()
    p.link_sketch("SK_boss", [])
    p.extrude("SK_boss", V(boss), "Boss", down=True, depth_expr=boss)
    p.sketch(pl, "SK_post_hole", zb)
    p.circle((0, G["r_post"]), G["d_post_hole"] / 2)
    p.dim_xy((0, G["r_post"]), None, '"r_post"')
    p.end_sketch()
    p.link_sketch("SK_post_hole", [])
    p.cut("SK_post_hole", "Post_hole", through_both=True)
    p.circ_pattern(["Boss", "Post_hole"], 3, "Post_pattern")
    # centre boss under the plate: carries the hex recess for the hub top and lets the pan-head M3 sit in a counterbore
    # below the tumbler base plane. Same bottom height as the post bosses, so it is also an up-stop for the lifted crown.
    p.sketch(pl, "SK_hub_boss", zb)
    p.circle((0, 0), G["d_hub_boss"] / 2)
    p.end_sketch()
    p.link_sketch("SK_hub_boss", [])
    p.extrude("SK_hub_boss", V(boss), "Hub_boss", down=True, depth_expr=boss)
    zs = zb - V(boss)
    pls = p.plane_y(zs, "PL_hub_seat")
    p.sketch(pls, "SK_hex", zs)
    p.hexagon(G["af_hex"])
    p.end_sketch()
    p.link_sketch("SK_hex", [])
    p.cut("SK_hex", "Hex_recess", depth=G["t_hex"], down=False, depth_expr='"t_hex"')
    # stepped hole: M3 clearance through the boss, counterbore for the pan head from the top
    zt = G["z_pt"]
    zc = zt - G["h_head"] - G["cbore_clr"]
    p.sketch("Front Plane", "SK_m3")
    p.centerline((0, zs), (0, zt))
    p.poly([(0, zs), (G["d_m3"] / 2, zs), (G["d_m3"] / 2, zc), (G["d_cbore"] / 2, zc), (G["d_cbore"] / 2, zt), (0, zt)])
    p.end_sketch()
    p.link_sketch("SK_m3", [])
    p.revolve("SK_m3", "Cbore_M3", angle=360, cut=True, angle_expr="360")
    web = zc - (zs + G["t_hex"])
    log(f"[plate] pan-head M3: counterbore bottom Y{zc:.2f}, hex recess top Y{zs + G['t_hex']:.2f} -> web {web:.2f} mm "
        f"under the head; hex corner wall in the boss {G['d_hub_boss'] / 2 - G['af_hex'] / math.sqrt(3):.2f} mm")
    r = report(p, "plate")
    log(f"[plate] bbox {p.bbox()}")
    log(f"[plate] save: {p.save(PARTS, (0.55, 0.57, 0.6))}")
    p.close()
    return r


def tooth_wedge(p, label, y, y_expr, r0, r1, r0_expr, r1_expr, down):
    """one radial tooth about +X: a plan wedge of half angle n_k*180/n_teeth at the root plane y, extruded h_tooth with
    a_flank draft. Each corner has its own x/y dimension, all linked to the globals."""
    ang = '"n_k"*180/"n_teeth"'
    a = G["n_k"] * 180 / G["n_teeth"]
    corners = []
    for r, rx in ((r0, r0_expr), (r1, r1_expr)):
        for sgn in (-1, 1):
            corners.append(((r * math.cos(math.radians(a)), sgn * r * math.sin(math.radians(a))),
                            f'{rx}*cos({ang})', f'{rx}*sin({ang})'))
    plane = p.plane_y(y, f"PL_{label}_root")
    p.sketch(plane, f"SK_{label}", y)
    (a0, _, _), (a1, _, _), (b0, _, _), (b1, _, _) = corners
    p.poly([a0, b0, b1, a1])
    for pt, xe, ye in corners:
        p.dim_xy(pt, xe, ye)
    p.end_sketch(fully=False)
    p.extrude(f"SK_{label}", G["h_tooth"], label, down=down, depth_expr='"h_tooth"', draft=G["a_flank"], draft_expr='"a_flank"')


# ---------------------------------------------------------------- cradle v5: lower v4.3E cradle + hub, posts, face gear
def build_cradle(app):
    """The v4.3E cradle has an imported feature history and no globals. A scratch copy is opened and features are appended
    in assembly coordinates, so everything below Y42 stays exactly the v4.3E geometry; the source file is not touched."""
    tmp = Path(os.environ["TEMP"]) / "iris86_cradle_src.SLDPRT"
    if tmp.exists():
        tmp.unlink()
    shutil.copy2(CRADLE_SRC, tmp)
    os.chmod(tmp, 0o666)
    p = Part(app, "iris86_cradle", G, open_path=tmp)
    seat = '"z_crown"+"t_floor"+"lift"'
    top = f'{seat}+"h_spigot"'
    post_top = '"z_pt"-"t_plate"'
    p.set_expr(X('"z_cup"', '"d_tool"/2', '"z_tool"', '"z_tool"-"z_cup"', seat, top, post_top, f'{seat}-"z_cup"',
                 '"h_spigot"', '"d_hub"', '"d_hub"/2', '"d_post"', '"d_post"/2', '"r_post"', '"af_spigot"/2',
                 '"af_spigot"/sqrt(3)/2', '"af_spigot"/sqrt(3)', '"af_spigot"', '"d_pilot_m3"', '"d_pilot_m3"/2',
                 '"d_m4_access"', '"d_m4_access"/2', '"z_m4"', f'{post_top}-"z_cup"'))
    # 1. remove the cup wall: floor flat at z_cup right out to the outer wall
    z0, zt = G["z_cup"], G["z_tool"]
    p.sketch("Front Plane", "SK_cut_cup")
    p.centerline((0, z0), (0, zt))
    p.poly([(0, z0), (G["d_tool"] / 2, z0), (G["d_tool"] / 2, zt), (0, zt)])
    p.end_sketch()
    p.link_sketch("SK_cut_cup", [])
    p.revolve("SK_cut_cup", "Cut_cup_wall", angle=360, cut=True, angle_expr="360")
    # 2. face gear on the floor; the teeth end in 45 deg slopes (printed, no trim needed), inside the crown groove
    tooth_wedge(p, "Tooth", z0, '"z_cup"', G["r_c0"], G["r_c1"], '"r_c0"', '"r_c1"', down=False)
    p.circ_pattern(["Tooth"], G["n_teeth"], "Teeth", n_expr='"n_teeth"', geometry=True)
    pl = "PL_Tooth_root"
    # 3. M4 access: the counterbore at R35 reaches under the tooth ring, so the teeth over it are removed
    p.sketch(pl, "SK_m4_access", z0)
    p.circle((0, -G["z_m4"]), G["d_m4_access"] / 2)
    p.dim_xy((0, -G["z_m4"]), None, '"z_m4"')
    p.end_sketch()
    p.link_sketch("SK_m4_access", [])
    p.cut("SK_m4_access", "M4_access", depth=G["h_tooth"] + 0.25, down=False, depth_expr='"h_tooth"+0.25')
    # 4. hub, hex spigot (0.1 per side in the plate's hex recess), posts, M3 pilot
    p.sketch(pl, "SK_hub", z0)
    p.circle((0, 0), G["d_hub"] / 2)
    p.end_sketch()
    p.link_sketch("SK_hub", [])
    p.extrude("SK_hub", V(f'{seat}-"z_cup"'), "Hub", depth_expr=f'{seat}-"z_cup"')
    ys = V(seat)
    pls = p.plane_y(ys, "PL_hub_seat")
    p.sketch(pls, "SK_spigot", ys)
    p.hexagon(G["af_spigot"])
    p.end_sketch()
    p.link_sketch("SK_spigot", [])
    p.extrude("SK_spigot", G["h_spigot"], "Spigot", depth_expr='"h_spigot"')
    p.sketch(pl, "SK_post", z0)
    p.circle((0, G["r_post"]), G["d_post"] / 2)
    p.dim_xy((0, G["r_post"]), None, '"r_post"')
    p.end_sketch()
    p.link_sketch("SK_post", [])
    p.extrude("SK_post", V(f'{post_top}-"z_cup"'), "Post", depth_expr=f'{post_top}-"z_cup"')
    p.circ_pattern(["Post"], 3, "Post_pattern")
    yt = V(top)
    plt = p.plane_y(yt, "PL_spigot_top")
    p.sketch(plt, "SK_pilot", yt)
    p.circle((0, 0), G["d_pilot_m3"] / 2)
    p.end_sketch()
    p.link_sketch("SK_pilot", [])
    p.cut("SK_pilot", "Pilot_M3", depth=yt - G["z_pilot"], down=True, depth_expr=f'{top}-"z_pilot"')
    r = report(p, "cradle")
    log(f"[cradle] bbox {p.bbox()}")
    log(f"[cradle] save: {p.save(PARTS, (0.25, 0.42, 0.62))}")
    p.close()
    return r


# ---------------------------------------------------------------- crown (turned by hand; face teeth lock it on the cradle)
def build_crown(app):
    p = Part(app, "iris86_crown", G)
    zf = '"z_crown"+"t_floor"'
    tip = '"z_crown"-"h_tooth"'
    p.set_expr(X('"z_crown"', zf, '"z_rim"', '"r_bore"', '"r_env"', '"r_wall_in"', '"z_rim"-"z_crown"', '"t_floor"',
                 '"r_env"-"r_wall_in"', '"r_wall_in"-"r_bore"', '"r_env"-"r_bore"', '"z_rim"-"z_crown"-"t_floor"',
                 '"w_cam"/2', '"w_win"/2', '"r_post"', '"r_post"*2', '"a_cam"', '"r_t0"', tip, '"r_t1"-"r_t0"', '"d_flute"',
                 '"d_flute"/2', '"z_flute0"', '"z_flute1"-"z_flute0"', '"r_pin0"', '"r_pin0"-"u_max"', '"u_max"',
                 '90-"a_cam"', '"a_cam"-90', '180-"a_cam"', '270-"a_cam"', '"a_cam"+90', '"a_cam"/2',
                 '("r_post"-"w_win"/2)*sin("a_cam")', '"h_tooth"', '"t_floor"+"h_tooth"', '"z_rim"-"z_crown"+"h_tooth"',
                 '"r_t0"-"r_bore"', '"r_env"-"r_t1"', '"r_env"-"r_t0"', '"w_win"/2*sin("a_cam")'))
    # 1. floor + wall, one revolved profile. The floor underside is flush with the tooth tips (it is the bed face when
    #    printed upright); the teeth stand in an annular groove R r_t0..r_t1 whose ceiling is the root plane z_crown.
    p.sketch("Front Plane", "SK_crown_profile")
    z0, z1, zr, zb = G["z_crown"], V(zf), G["z_rim"], V(tip)
    p.centerline((0, zb), (0, zr))
    p.poly([(G["r_bore"], zb), (G["r_t0"], zb), (G["r_t0"], z0), (G["r_t1"], z0), (G["r_t1"], zb), (G["r_env"], zb),
            (G["r_env"], zr), (G["r_wall_in"], zr), (G["r_wall_in"], z1), (G["r_bore"], z1)])
    p.end_sketch()
    p.link_sketch("SK_crown_profile", [])
    p.revolve("SK_crown_profile", "Body", angle=360, angle_expr="360")
    pl = p.plane_y(zb, "PL_crown_bottom")
    # 2. cam slot: Archimedean path r = r_pin0 - u_max*t/a_cam at crown-frame angle -t (the pin keeps its world angle
    #    while the crown turns +t), as an equation-driven curve, offset +-w_cam/2 with round caps; x4
    p.sketch(pl, "SK_cam", zb)
    th = math.radians(G["a_cam"])
    # globals inside the curve equation, so the cam follows r_pin0, u_max and a_cam; numeric fallback if refused
    xe = '("r_pin0"-"u_max"*t/("a_cam"*pi/180))*cos(t)'
    ye = '-("r_pin0"-"u_max"*t/("a_cam"*pi/180))*sin(t)'
    try:
        spl = p.equation_spline(xe, ye, 0, '"a_cam"*pi/180')
        log("[crown] cam curve driven by global variables")
    except RuntimeError:
        xe = f'({G["r_pin0"]}-{G["u_max"]}*t/{th:.6f})*cos(t)'
        ye = f'-({G["r_pin0"]}-{G["u_max"]}*t/{th:.6f})*sin(t)'
        spl = p.equation_spline(xe, ye, 0, round(th, 6))
        log("[crown] cam curve: globals refused in the curve equation, numeric values used")
    log(f"[crown] cam curve length {P(spl, 'GetLength') / MM:.2f} mm (expected ~35.9 for mm units)")
    p.offset_slot(spl, G["w_cam"] / 2)
    p.end_sketch()
    p.link_sketch("SK_cam", [])
    p.cut("SK_cam", "Cam_slot", through_both=True)
    p.circ_pattern(["Cam_slot"], 4, "Cam_pattern")
    # 3. windows for the 3 cradle posts: arc R r_post over a_cam, offset +-w_win/2; x3
    p.sketch(pl, "SK_window", zb)
    p.arc((0, 0), G["r_post"], 90 - G["a_cam"], 90)
    p.offset_slot(p.last_seg, G["w_win"] / 2)
    p.end_sketch()
    p.link_sketch("SK_window", [])
    p.cut("SK_window", "Post_window", through_both=True)
    p.circ_pattern(["Post_window"], 3, "Window_pattern")
    # 4. face teeth in the groove: radial wedge at the root plane, 45 deg draft down to the tip, wedge ends buried in the
    #    groove walls. Same wedge as the cradle teeth, so the flanks are parallel when meshed.
    tooth_wedge(p, "Tooth", G["z_crown"], '"z_crown"', G["r_w0"], G["r_w1"], '"r_w0"', '"r_w1"', down=True)
    p.circ_pattern(["Tooth"], G["n_teeth"], "Teeth", n_expr='"n_teeth"', geometry=True)
    # 5. grip flutes on the outside
    plf = p.plane_y(G["z_flute0"], "PL_flute_bottom")
    p.sketch(plf, "SK_flute", G["z_flute0"])
    p.circle((G["r_env"], 0), G["d_flute"] / 2)
    p.dim_xy((G["r_env"], 0), '"r_env"', None)
    p.end_sketch()
    p.link_sketch("SK_flute", [])
    p.cut("SK_flute", "Flute", depth=G["z_flute1"] - G["z_flute0"], down=False, depth_expr='"z_flute1"-"z_flute0"')
    p.circ_pattern(["Flute"], G["n_flute"], "Flutes", n_expr='"n_flute"', geometry=True)
    r = report(p, "crown")
    log(f"[crown] bbox {p.bbox()}")
    log(f"[crown] save: {p.save(PARTS, (0.45, 0.32, 0.72))}")
    p.close()
    return r


# ---------------------------------------------------------------- assemblies + SolidWorks interference detection
# Parts are modelled in assembly coordinates, so each component's pose is a rotation about the iris axis (model +Y;
# plan CCW = +rotation) plus, for the moving units, a slide u along their own mid-axis toward the centre. Components are
# placed by transform and fixed: the states are kinematic snapshots, not a mated mechanism.
def pose(beta_deg, slide=0.0, lift=0.0):
    """SolidWorks transform array: local point p -> p R + t (row vectors); rotation beta about +Y, then slide/lift"""
    b = math.radians(beta_deg)
    c, s = math.cos(b), math.sin(b)
    rot = [c, 0, -s, 0, 1, 0, s, 0, c]
    t = [-slide * c * MM, lift * MM, slide * s * MM]
    return rot + t + [1.0, 0, 0, 0]


def build_asm(app):
    from win32com.client import VARIANT
    import pythoncom
    from swkit import NOTHING, script_prefs
    script_prefs(app)
    u, th, lift = G["u_max"], G["a_cam"], G["lift"]
    # state -> (stick/bridge/pin travel u mm, crown rotation deg, crown lift mm, save as SLDASM + STEP)
    # teeth interlock at crown angles 1.5 + 3k deg (crown and cradle teeth share one seed angle)
    locked = lambda deg: (u * deg / th, deg, 0.0)
    states = dict(open=locked(1.5) + (True,), half=locked(34.5) + (False,), closed=locked(67.5) + (True,),
                  lifted_0=(0.0, 0.0, lift, False), lifted_70=(u, th, lift, False))
    mu = P(app, "GetMathUtility")
    mu._FlagAsMethod("CreateTransform")                      # late binding treats it as a property otherwise
    for nm in ("cradle", "crown", "plate", "stick", "bridge", "pin"):                                           # components must be loaded before AddComponent5
        e = VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
        w = VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
        app.OpenDoc6(str(PARTS / f"iris86_{nm}.SLDPRT"), 1, 1 | 2, "", e, w)    # silent, read-only
    app.NewDocument(app.GetUserPreferenceStringValue(9), 0, 0, 0)            # swDefaultTemplateAssembly
    asm = app.ActiveDoc
    comps = {}
    for nm in ("cradle", "crown", "plate"):
        comps[nm] = asm.AddComponent5(str(PARTS / f"iris86_{nm}.SLDPRT"), 0, "", False, "", 0, 0, 0)
    for k, mid in enumerate(STICK_MIDS):
        for nm in ("stick", "bridge", "pin"):
            comps[f"{nm}{k}"] = asm.AddComponent5(str(PARTS / f"iris86_{nm}.SLDPRT"), 0, "", False, "", 0, 0, 0)

    def place(state):
        su, sth, slift, _ = states[state]
        for key, c in comps.items():
            if key == "crown":
                arr = pose(sth, 0.0, slift)
            elif key in ("plate", "cradle"):
                arr = pose(0.0)
            else:
                arr = pose(STICK_MIDS[int(key[-1])], su)
            c.Transform2 = mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, arr))
        P(asm, "EditRebuild3")

    def interferences():
        idm = P(asm, "InterferenceDetectionManager")
        idm.TreatCoincidenceAsInterference = False
        idm.TreatSubAssembliesAsComponents = True
        idm.IncludeMultibodyPartInterferences = False
        idm.UseTransform = True
        res = []
        for itf in P(idm, "GetInterferences") or []:
            cs = [P(c, "Name2") for c in P(itf, "Components")]
            res.append((sorted(cs), P(itf, "Volume") * 1e9))
        P(idm, "Done")
        return res

    place("open")
    box = comps["stick1"].GetBox(False, False)
    log(f"[asm] stick1 (mid 90 deg) box x {box[0]/MM:.1f}..{box[3]/MM:.1f}, z {box[2]/MM:.1f}..{box[5]/MM:.1f} "
        f"(expected around x 0, z negative = plan +y)")
    out = {}
    for st in states:
        place(st)
        res = interferences()
        out[st] = res
        log(f"[asm] {st}: u {states[st][0]:.2f} mm, crown {states[st][1]:.1f} deg, lift {states[st][2]:.1f} mm -> "
            f"{len(res)} interference(s)")
        for cs, v in res:
            log(f"        {' + '.join(cs)}: {v:.3f} mm^3")
        if states[st][3]:
            path = HERE / f"iris86_{st}.SLDASM"
            if path.exists():
                path.unlink()
            e = VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
            w = VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
            ok = asm.Extension.SaveAs(str(path), 0, 1, NOTHING, e, w)
            step = HERE / f"iris86_{st}.STEP"
            if step.exists():
                step.unlink()
            ok2 = asm.Extension.SaveAs(str(step), 0, 1, NOTHING, e, w)
            log(f"[asm] saved {path.name}: {ok}, {step.name}: {ok2}")
    (HERE / "interference.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    app.CloseAllDocuments(True)
    return out


def connect():
    app = win32com.client.Dispatch("SldWorks.Application")
    app.Visible = True
    return app


def main():
    want = set(sys.argv[1:]) or {"stick", "bridge", "pin", "plate", "crown", "cradle", "asm"}
    app = connect()
    log(f"SolidWorks {P(app, 'RevisionNumber')}")
    try:
        run(app, want)
    finally:
        restore_prefs(app)
    (HERE / "build_log.txt").write_text("\n".join(LOG), encoding="utf-8")


def run(app, want):
    if "stick" in want:
        build_stick(app)
    if "bridge" in want:
        build_bridge(app)
    if "pin" in want:
        build_pin(app)
    if "plate" in want:
        build_plate(app)
    if "crown" in want:
        build_crown(app)
    if "cradle" in want:
        build_cradle(app)
    if "asm" in want:
        build_asm(app)


if __name__ == "__main__":
    main()
