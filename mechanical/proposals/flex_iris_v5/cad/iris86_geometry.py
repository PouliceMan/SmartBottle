r"""
iris86_geometry.py — 2D outlines and stack heights for the Ø86 flex-stick iris sub-assembly (step 1 of 2).

Reuses the clash-checked plan geometry of ../flex_iris_v5_model.py and adds the "tilt-managed" changes:
  - stick and bridge form one rigid unit: each foot is screwed into a 1.4 mm pocket in a 3.0 mm bridge, so the unit holds the
    2.5 mm guide plate with 0.1 mm play (was 0.2 sliding clearance);
  - the tilt couple is reacted between the stick's outer bottom edge (plate top) and the bridge's inner edge (plate underside),
    both on PTFE tape;
  - crown lift for unlocking reduced to 1.2 mm (teeth 0.9 deep) to make room for the thicker bridge.
Writes iris86_parts.json (read by iris86_build_freecad.py) and iris86_checks.txt.
Run: C:\Python314\python.exe iris86_geometry.py
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from shapely.geometry import Point, LineString, Polygon, mapping
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import flex_iris_v5_model as m  # noqa: E402  (plan geometry, parameters)

LOG = []


def log(s=""):
    print(s)
    LOG.append(s)


# ---------------------------------------------------------------- vertical stack (Z = assembly Y, table = 0)
Z = dict(
    crown_teeth_tip=42.1, crown_floor=(43.0, 45.5), crown_rim=81.0, crown_lift=1.2,
    boss_bottom=46.7,                     # = crown floor top when lifted (45.5 + 1.2): up-stop
    bridge=(46.9, 49.9), pocket=1.4,
    plate=(50.0, 52.5),
    stick=(52.5, 80.5),
    pin_tip=43.3, pin_hole_depth=2.5,
)
PLATE_PLAY = Z["plate"][0] - Z["bridge"][1]          # 0.1
FOOT_BOTTOM = Z["bridge"][1] - Z["pocket"]            # foot reaches 1.4 into the bridge pocket
POCKET_CLR = 0.1

# stick cross-section vs height above the plate (offsets of the inner face from rho and of the outer face from rho + H)
# z0: inner 45 deg base chamfer 1.5 (into the tumbler's bottom-edge radius, assumed >= 3 mm); outer flare 1.3 (trimmed to R41.0)
# 1.5-14.5: inner face relieved 0.5; outer flare tapers out by z = 15
# 15-27: contact pad (inner face on rho); 27.5-28: top relieved 0.5 with a 45 deg lead-in
STICK_SECTIONS = [(0.0, -1.0, 1.3), (1.5, 0.5, 1.3 * (1 - 1.5 / 15)), (14.5, 0.5, 1.3 * 0.5 / 15),
                  (15.0, 0.0, 0.0), (27.0, 0.0, 0.0), (27.5, 0.5, 0.0), (28.0, 0.5, 0.0)]
N_ARC = 61


def coords(poly):
    return [list(map(float, p)) for p in poly.exterior.coords[:-1]]


def poly_json(g):
    g = g.buffer(0)
    polys = list(getattr(g, "geoms", [g]))
    return [{"outer": coords(p), "holes": [[list(map(float, q)) for q in h.coords[:-1]] for h in p.interiors]}
            for p in polys if p.area > 0.01]


def stick_section(d_in, d_out):
    c = m.R_M0 - m.RHO
    a = np.linspace(-m.AL_END, m.AL_END, N_ARC)
    r_in, r_out = m.RHO + d_in, m.RHO + m.H + d_out
    out = [(c + r_out * math.cos(t), r_out * math.sin(t)) for t in a]
    inn = [(c + r_in * math.cos(t), r_in * math.sin(t)) for t in a[::-1]]
    return [list(p) for p in out + inn]


def foot_polys():
    return [m.band_local(m.RHO - m.FOOT_IN, m.RHO + m.H, s * m.AL_FOOT - m.DAL_FOOT, s * m.AL_FOOT + m.DAL_FOOT)
            for s in (-1, 1)]


def main():
    feet = foot_polys()
    foot_c = [list(f.centroid.coords[0]) for f in feet]
    pocket = unary_union([f.buffer(POCKET_CLR, 8) for f in feet])
    bridge = m.BRIDGE_L
    # plate slots (world, per stick) and post holes
    slots = []
    for k in range(m.N_ST):
        for f in feet:
            sw = unary_union([m.place(f, k, u) for u in np.linspace(0, m.U_MAX, 22)]).convex_hull.buffer(m.SLOT_CLR, 16)
            slots.append(sw)
    posts = [(m.R_POST * math.cos(math.radians(a)), m.R_POST * math.sin(math.radians(a))) for a in m.POST_ANG]
    plate = Point(0, 0).buffer(m.R_PLATE, 180).difference(unary_union(slots))
    # crown floor
    cam = []
    for k in range(m.N_ST):
        pts = [((m.R_PIN0 - u) * math.cos(math.radians(m.MID[k] - m.theta_of_u(u))),
                (m.R_PIN0 - u) * math.sin(math.radians(m.MID[k] - m.theta_of_u(u)))) for u in np.linspace(0, m.U_MAX, 80)]
        cam.append(LineString(pts).buffer(m.SLOT_W / 2, 16))
    win = [LineString([(m.R_POST * math.cos(math.radians(a - t)), m.R_POST * math.sin(math.radians(a - t)))
                       for t in np.linspace(0, m.THETA, 50)]).buffer(m.POST_D / 2 + 0.3, 16) for a in m.POST_ANG]
    floor = Point(0, 0).buffer(m.CROWN_IN + 0.5, 360)   # outer skin comes from the true-cylinder wall (no faceted/round overlap)
    floor = floor.difference(Point(0, 0).buffer(m.R_CROWN_BORE, 90)).difference(
        unary_union(cam + win))

    parts = dict(
        Z=Z, mid=m.MID, u_max=m.U_MAX, theta_max=m.THETA, r_env=m.R_ENV, crown_in=m.CROWN_IN, r_bore=m.R_CROWN_BORE,
        r_teeth=m.R_TEETH, z_teeth=m.Z_TEETH, r_trim=m.R_STICK_TRIM, r_plate=m.R_PLATE, r_pin0=m.R_PIN0, pin_d=m.PIN_D,
        posts=posts, post_hole_d=m.POST_D + 0.2, boss_d=m.POST_BOSS_D,
        stick_sections=[{"z": z, "pts": stick_section(di, do)} for z, di, do in STICK_SECTIONS],
        feet=[coords(f) for f in feet], foot_centres=foot_c, foot_bottom=FOOT_BOTTOM,
        bridge=poly_json(bridge), pocket=poly_json(pocket),
        plate=poly_json(plate), crown_floor=poly_json(floor),
    )
    (HERE / "iris86_parts.json").write_text(json.dumps(parts), encoding="utf-8")

    # rigid-unit tilt check (replaces the sliding-bridge case of the v5 design, section 6)
    log("Ø86 iris, tilt-managed sub-assembly — stack and rigid-unit tilt check")
    for kname, v in Z.items():
        log(f"  {kname:16s} {v}")
    x_pivot = m.R_STICK_TRIM                                  # outer bottom edge of the stick middle (flared to R41.0)
    x_hold = min(p[0] for p in bridge.exterior.coords) if bridge.geom_type == "Polygon" else bridge.bounds[0]
    x_hold += 1.5                                            # contact band ~3 mm wide at the inner edge
    arm = x_pivot - x_hold
    P = 30.0
    for h_c, case in ((21.0, "pad centroid 21 mm (grip zone only)"), (12.0, "pad centroid 12 mm")):
        M = P * (h_c + (Z["plate"][1] - (Z["bridge"][0] + Z["bridge"][1]) / 2))
        V = M / arm
        slop = math.degrees(PLATE_PLAY / arm)
        log(f"  {case}: M {M:.0f} N*mm/stick; arm {arm:.1f} mm (stick edge R{x_pivot:.1f} to bridge inner edge "
            f"x {x_hold:.1f}); couple {V:.0f} N; play {PLATE_PLAY:.1f} mm -> {slop:.2f} deg = {math.radians(slop)*h_c:.2f} mm "
            f"at the pad; drag PTFE {m.MU_PTFE*V:.1f} N = {100*m.MU_PTFE*V/P:.0f} % of the clamp "
            f"(dry PLA {100*m.MU_PP*V/P:.0f} %)")
    log(f"  plate local bending: the couple acts down at R{x_pivot:.0f} (stick edge) and up at x{x_hold:.0f} (bridge edge) "
        f"on the 2.5 mm plate -> check in FEA")
    (HERE / "iris86_checks.txt").write_text("\n".join(LOG), encoding="utf-8")


if __name__ == "__main__":
    main()
