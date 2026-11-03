r"""
iris86_build_freecad.py — builds the Ø86 flex-stick iris sub-assembly in FreeCAD from iris86_parts.json (step 2 of 2).

Parts: crown, guide plate, 4 sticks, 4 bridges, 4 Ø3 pins, 8 M2 x 6 countersunk screws, 1 M3 x 10 countersunk screw.
The cradle, hub/posts and tumbler are NOT modelled (only their interfaces: hex recess, post holes, crown bore).
Frame: X/Y plan, Z = assembly height (table = 0). Stick k's mid-axis points along MID[k] deg.

Outputs (next to this file, in out/):
  iris86_assembly_open.step   all parts at crown 0 deg (open), names kept
  <part>.step / <part>.stl     one per unique part, in its assembled position (stick/bridge 0 = mid-axis +X)
  iris86_mesh.json             tessellation for the HTML viewer
  iris86_interference.txt      pairwise clash check at 4 states (open, half, closed; crown down and lifted)
  iris86_sections.json         section outlines for the drawings
Run (short working dir, see CLAUDE.md):
  set IRIS_DIR=<this folder>  &&  "C:\Program Files\FreeCAD 1.1\bin\freecadcmd.exe" iris86_build_freecad.py
"""
import json
import math
import os
import time

import FreeCAD as App
import Part
import Mesh
import Import

V = App.Vector
DIR = os.environ["IRIS_DIR"]
OUT = os.path.join(DIR, "out")
os.makedirs(OUT, exist_ok=True)
P = json.load(open(os.path.join(DIR, "iris86_parts.json"), encoding="utf-8"))
Z = P["Z"]
LOG = []


def log(s=""):
    print(s, flush=True)
    LOG.append(s)


# ---------------------------------------------------------------- helpers
def wire(pts, z):
    vs = [V(x, y, z) for x, y in pts]
    return Part.makePolygon(vs + [vs[0]])


def ext(face, dz):
    """extrude and make sure the solid is not inside-out (a clockwise outline gives a negative volume)"""
    s = face.extrude(V(0, 0, dz))
    if s.Volume < 0:
        s.reverse()
    return s


def prism(polys, z0, z1):
    """polys: list of {'outer': [...], 'holes': [[...]]} -> solid between z0 and z1."""
    solids = []
    for p in polys:
        s = ext(Part.Face(wire(p["outer"], z0)), z1 - z0)
        for h in p["holes"]:
            s = s.cut(ext(Part.Face(wire(h, z0 - 1)), z1 - z0 + 2))
        solids.append(s)
    out = solids[0]
    for s in solids[1:]:
        out = out.fuse(s)
    return out.removeSplitter()


def cyl(r, z0, z1, x=0.0, y=0.0):
    return Part.makeCylinder(r, z1 - z0, V(x, y, z0), V(0, 0, 1))


def csk_cut(x, y, z_face, d_head, d_hole, depth, up=True):
    """countersink (90 deg) + through hole; up=True: head on the face at z_face looking down (-Z)."""
    h_cone = (d_head - d_hole) / 2
    if up:      # head at the bottom face, screw goes +Z
        cone = Part.makeCone(d_head / 2, d_hole / 2, h_cone, V(x, y, z_face), V(0, 0, 1))
        hole = cyl(d_hole / 2, z_face - 0.1, z_face + depth, x, y)
    else:       # head at the top face, screw goes -Z
        cone = Part.makeCone(d_head / 2, d_hole / 2, h_cone, V(x, y, z_face), V(0, 0, -1))
        hole = cyl(d_hole / 2, z_face - depth, z_face + 0.1, x, y)
    return cone.fuse(hole)


def placed(shape, k, u=0.0):
    s = shape.copy()
    s.translate(V(-u, 0, 0))
    s.rotate(V(0, 0, 0), V(0, 0, 1), P["mid"][k])
    return s


# ---------------------------------------------------------------- parts (stick/bridge/pin/screw in the local frame of stick 0)
def build_stick():
    z0 = Z["stick"][0]
    secs = [wire(s["pts"], z0 + s["z"]) for s in P["stick_sections"]]
    body = Part.makeLoft(secs, True, True)
    if body.Volume < 0:
        body.reverse()
    for f, c in zip(P["feet"], P["foot_centres"]):
        foot = ext(Part.Face(wire(f, P["foot_bottom"])), z0 + 0.6 - P["foot_bottom"])
        foot = foot.cut(cyl(0.8, P["foot_bottom"] - 0.1, P["foot_bottom"] + 6.0, c[0], c[1]))   # M2 pilot Ø1.6 x 6
        body = body.fuse(foot)
    body = body.common(cyl(P["r_trim"], P["foot_bottom"] - 1, Z["stick"][1] + 1))   # stick ends and feet -> 0.4 to the crown wall
    return body.removeSplitter()


def build_bridge():
    z0, z1 = Z["bridge"]
    b = prism(P["bridge"], z0, z1)
    b = b.cut(prism(P["pocket"], z1 - Z["pocket"], z1 + 1))
    for c in P["foot_centres"]:
        b = b.cut(csk_cut(c[0], c[1], z0, 3.8, 2.2, 5.0, up=True))
    b = b.cut(cyl(P["pin_d"] / 2, z0 - 0.1, z0 + Z["pin_hole_depth"], P["r_pin0"], 0))   # Ø3 press (print Ø2.95)
    return b.removeSplitter()


def build_pin():
    return cyl(P["pin_d"] / 2, Z["pin_tip"], Z["bridge"][0] + Z["pin_hole_depth"], P["r_pin0"], 0)


def build_m2(c):
    z0 = Z["bridge"][0]
    head = Part.makeCone(1.9, 1.0, 0.9, V(c[0], c[1], z0), V(0, 0, 1))
    return head.fuse(cyl(0.8, z0 + 0.9, z0 + 6.0, c[0], c[1])).removeSplitter()   # core Ø1.6 (thread cuts the pilot)


def build_m3():
    zt = Z["plate"][1]
    head = Part.makeCone(3.0, 1.7, 1.3, V(0, 0, zt), V(0, 0, -1))
    return head.fuse(cyl(1.25, zt - 10.0, zt - 1.3)).removeSplitter()


def build_plate():
    z0, z1 = Z["plate"]
    p = prism(P["plate"], z0, z1)
    for x, y in P["posts"]:
        boss = cyl(P["boss_d"] / 2, Z["boss_bottom"], z0 + 0.01, x, y)
        p = p.fuse(boss)
        p = p.cut(cyl(P["post_hole_d"] / 2, Z["boss_bottom"] - 0.1, z0, x, y))
    af = 13.2                                             # hex recess for the hub top (across flats)
    r = af / math.sqrt(3)
    hexw = wire([(r * math.cos(math.radians(30 + 60 * i)), r * math.sin(math.radians(30 + 60 * i))) for i in range(6)], z0 - 0.1)
    p = p.cut(ext(Part.Face(hexw), 1.6))
    p = p.cut(csk_cut(0, 0, z1, 6.0, 3.4, 4.0, up=False))
    return p.removeSplitter()


def build_crown():
    z0, z1 = Z["crown_floor"]
    floor = prism(P["crown_floor"], z0, z1)
    wall = cyl(P["r_env"], z0, Z["crown_rim"]).cut(cyl(P["crown_in"], z0 - 0.1, Z["crown_rim"] + 0.1))
    # outer grip flutes: 48 shallow vertical grooves R0.6 from Y58 to Y80
    flutes = [cyl(0.6, 58.0, 80.0, P["r_env"] * math.cos(math.radians(7.5 * i)), P["r_env"] * math.sin(math.radians(7.5 * i)))
              for i in range(48)]
    wall = wall.cut(Part.makeCompound(flutes))
    # face teeth under the floor: truncated 90 deg V, 0.9 high, z = 120
    r0, r1 = P["r_teeth"]
    tip = Z["crown_teeth_tip"]
    zr = z0 + 0.4                                         # tooth roots overlap 0.4 into the floor (no coincident faces)
    w0 = 0.9 + 0.4                                        # flank continued at 45 deg into the floor
    tri = Part.Face(Part.makePolygon([V(r0, -w0, zr), V(r0, w0, zr), V(r0, 0.1, tip), V(r0, -0.1, tip), V(r0, -w0, zr)]))
    tooth = tri.extrude(V(r1 - r0 - 0.05, 0, 0))
    if tooth.Volume < 0:
        tooth.reverse()
    teeth = []
    for i in range(P["z_teeth"]):
        t = tooth.copy()
        t.rotate(V(0, 0, 0), V(0, 0, 1), 360.0 * i / P["z_teeth"])
        teeth.append(t)
    crown = floor.fuse(wall)
    ring = teeth[0].multiFuse(teeth[1:])
    crown = crown.fuse(ring).removeSplitter()
    if crown.Volume < 0:
        crown.reverse()
    return crown


# ---------------------------------------------------------------- build
t0 = time.time()
stick, bridge, pin, m3 = build_stick(), build_bridge(), build_pin(), build_m3()
m2 = [build_m2(c) for c in P["foot_centres"]]
plate, crown = build_plate(), build_crown()
log(f"built in {time.time()-t0:.0f} s; volumes mm^3: stick {stick.Volume:.0f}, bridge {bridge.Volume:.0f}, plate {plate.Volume:.0f}, "
    f"crown {crown.Volume:.0f}; valid: " + ", ".join(f"{n} {s.isValid()}" for n, s in
                                                     [("stick", stick), ("bridge", bridge), ("plate", plate), ("crown", crown)]))
RHO_PLA = 1.24e-3   # g/mm^3, PLA, assumed (100 % infill upper bound)
log(f"mass (solid PLA, upper bound): crown {crown.Volume*RHO_PLA:.0f} g, plate {plate.Volume*RHO_PLA:.0f} g, "
    f"4 sticks {4*stick.Volume*RHO_PLA:.0f} g, 4 bridges {4*bridge.Volume*RHO_PLA:.0f} g")
bb = stick.BoundBox
log(f"stick bounding box (local): x {bb.XMin:.2f}..{bb.XMax:.2f}, y {bb.YMin:.2f}..{bb.YMax:.2f}, z {bb.ZMin:.2f}..{bb.ZMax:.2f}")


def assembly(u=0.0, lifted=False):
    th = P["theta_max"] * u / P["u_max"]
    c = crown.copy()
    c.rotate(V(0, 0, 0), V(0, 0, 1), th)
    if lifted:
        c.translate(V(0, 0, Z["crown_lift"]))
    parts = [("crown", c), ("plate", plate.copy())]
    for k in range(4):
        parts += [(f"stick{k}", placed(stick, k, u)), (f"bridge{k}", placed(bridge, k, u)), (f"pin{k}", placed(pin, k, u))]
        parts += [(f"m2_{k}{j}", placed(m2[j], k, u)) for j in range(2)]
    parts.append(("m3", m3.copy()))
    return parts


# ---------------------------------------------------------------- export
doc = App.newDocument("iris86")
objs = []
for name, shp in assembly(0.0):
    o = doc.addObject("Part::Feature", name)
    o.Shape = shp
    objs.append(o)
Import.export(objs, os.path.join(OUT, "iris86_assembly_open.step"))
for name, shp in [("crown", crown), ("guide_plate", plate), ("stick", stick), ("bridge", bridge)]:
    shp.exportStep(os.path.join(OUT, f"{name}.step"))
    pts, tris = shp.tessellate(0.03)        # MeshPart.meshFromShape segfaults on the toothed crown in FreeCAD 1.1.3
    Mesh.Mesh([[pts[i] for i in t] for t in tris]).write(os.path.join(OUT, f"{name}.stl"))
log("exported STEP/STL")

# ---------------------------------------------------------------- interference
INTENDED = {("pin", "bridge"), ("m2", "bridge"), ("m2", "stick")}   # press fit / screw seated in its countersink / thread


def kind(n):
    return n.split("_")[0] if "_" in n else n.rstrip("0123456789") if n != "m3" else "m3"


def same_unit(a, b):
    return a[-1:] == b[-1:] or (a.startswith("m2_") and a[3] == b[-1]) or (b.startswith("m2_") and b[3] == a[-1])


log("\nInterference (common volume > 0.05 mm^3), contacts listed separately")
for u, lifted in ((0.0, False), (P["u_max"] / 2, True), (P["u_max"], False), (P["u_max"], True)):
    parts = assembly(u, lifted)
    clashes, min_gap = [], {}
    for i in range(len(parts)):
        for j in range(i + 1, len(parts)):
            (na, a), (nb, b) = parts[i], parts[j]
            if not a.BoundBox.intersect(b.BoundBox):
                continue
            ka, kb = kind(na), kind(nb)
            if ((ka, kb) in INTENDED or (kb, ka) in INTENDED) and same_unit(na, nb):
                continue
            v = a.common(b).Volume
            if v > 0.05:
                clashes.append(f"{na}/{nb} {v:.2f}")
    log(f"  u {u:.1f} mm, crown {P['theta_max']*u/P['u_max']:.0f} deg, {'lifted' if lifted else 'locked'}: "
        + ("no clashes" if not clashes else "CLASH " + "; ".join(clashes)))

# key clearances at closed position
parts = dict(assembly(P["u_max"], True))
for a, b in (("stick0", "crown"), ("stick0", "stick1"), ("bridge0", "bridge1"), ("bridge0", "crown"), ("pin0", "crown"),
             ("bridge0", "plate"), ("stick0", "plate")):
    log(f"  min distance {a}-{b} (closed, lifted): {parts[a].distToShape(parts[b])[0]:.2f} mm")
parts = dict(assembly(0.0, False))
d, pts, _ = parts['stick0'].distToShape(parts['crown'])
a, b = pts[0]
log(f"  min distance stick0-crown (open, locked): {d:.2f} mm between stick ({a.x:.2f}, {a.y:.2f}, {a.z:.2f}) "
    f"R{math.hypot(a.x, a.y):.2f} and crown ({b.x:.2f}, {b.y:.2f}, {b.z:.2f}) R{math.hypot(b.x, b.y):.2f}")

# ---------------------------------------------------------------- tessellation for the viewer
mesh = {}
for name, shp in [("crown", crown), ("plate", plate), ("stick", stick), ("bridge", bridge), ("pin", pin), ("m3", m3)] + \
                 [(f"m2_{j}", m2[j]) for j in range(2)]:
    pts, tris = shp.tessellate(0.05)
    mesh[name] = {"v": [round(c, 3) for p in pts for c in (p.x, p.y, p.z)], "f": [i for t in tris for i in t]}
mesh["meta"] = {"mid": P["mid"], "u_max": P["u_max"], "theta_max": P["theta_max"], "lift": Z["crown_lift"],
                "pad": [Z["stick"][0] + 15, Z["stick"][0] + 27], "z_plate_top": Z["plate"][1], "r_pin0": P["r_pin0"]}
json.dump(mesh, open(os.path.join(OUT, "iris86_mesh.json"), "w"))

# ---------------------------------------------------------------- sections for drawings: plane y = 0 (stick 0 mid-axis)
sec = {}
for state, u in (("open", 0.0), ("closed", P["u_max"])):
    out = []
    for name, shp in assembly(u):
        if shp.BoundBox.YMin > 0 or shp.BoundBox.YMax < 0:
            continue
        for w in shp.slice(V(0, 1, 0), 0.0):
            pts = w.discretize(Deflection=0.02)
            out.append({"part": name, "pts": [[round(p.x, 3), round(p.z, 3)] for p in pts]})
    sec[state] = out
plan = []
for zc, label in ((Z["stick"][0] + 21, "pad"), (sum(Z["bridge"]) / 2, "bridge"), (sum(Z["crown_floor"]) / 2, "crown_floor"),
                  (sum(Z["plate"]) / 2, "plate")):
    o = []
    for name, shp in assembly(0.0):
        if shp.BoundBox.ZMin > zc or shp.BoundBox.ZMax < zc:
            continue
        for w in shp.slice(V(0, 0, 1), zc):
            o.append({"part": name, "pts": [[round(p.x, 3), round(p.y, 3)] for p in w.discretize(Deflection=0.02)]})
    plan.append({"label": label, "z": zc, "wires": o})
sec["plan"] = plan
json.dump(sec, open(os.path.join(OUT, "iris86_sections.json"), "w"))
open(os.path.join(OUT, "iris86_interference.txt"), "w", encoding="utf-8").write("\n".join(LOG))
log(f"done in {time.time()-t0:.0f} s")
