"""v4.4 print project: Part 4 + Part 5 on one Bambu Lab X1C plate, PLA (pattern of build_print_projects_v4_3E.py).

Part 5 prints upside down (top face on the bed, as before): pocket floors become short bridges, the USB-C lintel
(Y 13..14) is the first 1.0 mm, the E-6 ledges are bridged steps. Part 4 prints upright with the 7.2-7.8 @ 0.15 range
(overload-stop face 7.65 on a layer top).
Also reports the wall lines Orca lays at the USB-C pocket corners and around the switch (perimeter count along a ray
from the pocket corner to the outer surface, on three layers).

Usage (system python with trimesh, from a short working dir):   python build_print_projects_v4_4.py
"""
import os, re, sys, math, zipfile
import numpy as np

import build_print_projects as bp
from build_print_projects_v4_3E import times, layer_heights

MECH = bp.MECH
V44 = os.path.join(MECH, 'cad_models', 'exports', 'v4.4')
OUT = os.path.join(MECH, 'print')
NAME = 'SB_PLA_X1C_part4_part5_v44'
PARTS = {
    'part4': (os.path.join(V44, 'SmartBottle_v4.4_Part4_MidChassis.STL'), +1),
    'part5': (os.path.join(V44, 'SmartBottle_v4.4_Part5_Baseplate.STL'), -1),
}
PROJ = dict(machine='m_x1c.json', process='p_x1c.json', filament='f_pla.json',
            overrides={'curr_bed_type': 'Textured PEI Plate', 'hole_to_polyhole': '1', 'wall_generator': 'arachne'},
            objects={'part4': {}, 'part5': {}},
            ranges={'part4': [(7.2, 7.8, 0.15)]},
            # part5 print z = 14 - Y: lintel 1.0, HX711 floor 4.0, window sill 5.0, PCB ledges 6.2, E-6 channel 7.7,
            # battery floor 10.5, switch floor 12.7
            checks={'part4': [5.0, 5.8, 7.65, 7.8, 8.0, 17.4], 'part5': [1.0, 4.0, 5.0, 6.2, 7.7, 10.5, 12.7]})

# rays (model X, Z) from a cavity corner outward, for the perimeter count. Part 5 inverted: bed x = X, bed y = Z.
RAYS = {
    'USB PCB-zone chamfer end (+X)': ((8.25, 40.5), None),
    'USB PCB-zone chamfer end (-X)': ((-8.25, 40.5), None),
    'USB nose corner (+X)':          ((5.0, 41.5), None),
    'switch flange pocket -> wall':  ((38.02, 6.7), (1.0, 0.0)),
    'switch pin zone -> battery':    ((27.62, 6.0), (-1.0, 0.0)),
}


def wall_segments(gcode, obj, z_want):
    """Wall extrusion segments (x0, y0, x1, y1) of one object on the layer whose top is z_want."""
    segs, z, cur_obj, typ, x, y, e_rel = [], None, None, '', 0.0, 0.0, True
    for line in gcode.splitlines():
        if line.startswith('; Z_HEIGHT: '):
            z = round(float(line[12:]), 3)
        elif line.startswith('; printing object '):
            cur_obj = line[18:].split(' id:')[0].replace('.stl', '')
        elif line.startswith('; stop printing object '):
            cur_obj = None
        elif line.startswith('; FEATURE: '):
            typ = line[11:].strip()
        elif line.startswith(('G1 ', 'G0 ', 'G2 ', 'G3 ')):
            mx = re.search(r'X([-\d.]+)', line); my = re.search(r'Y([-\d.]+)', line); me = re.search(r' E([-\d.]+)', line)
            nx = float(mx.group(1)) if mx else x
            ny = float(my.group(1)) if my else y
            if (me and float(me.group(1)) > 0 and cur_obj == obj and z is not None and abs(z - z_want) < 1e-3
                    and 'wall' in typ.lower()):
                if line.startswith(('G2 ', 'G3 ')):          # Orca arc fitting: split the arc into short chords
                    i_ = float(re.search(r'I([-\d.]+)', line).group(1)); j_ = float(re.search(r'J([-\d.]+)', line).group(1))
                    cx, cy = x + i_, y + j_
                    a0, a1 = math.atan2(y - cy, x - cx), math.atan2(ny - cy, nx - cx)
                    r = math.hypot(i_, j_)
                    if line.startswith('G2 '):              # clockwise
                        while a1 >= a0: a1 -= 2 * math.pi
                    else:
                        while a1 <= a0: a1 += 2 * math.pi
                    n = max(2, int(abs(a1 - a0) * r / 0.3))
                    pts = [(cx + r * math.cos(a0 + (a1 - a0) * k / n), cy + r * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]
                    segs += [(p[0], p[1], q[0], q[1]) for p, q in zip(pts, pts[1:])]
                else:
                    segs.append((x, y, nx, ny))
            x, y = nx, ny
    return segs


def count_crossings(segs, p0, p1):
    def inter(a, b, c, d):
        def cr(o, p, q):
            return (p[0] - o[0]) * (q[1] - o[1]) - (p[1] - o[1]) * (q[0] - o[0])
        return cr(a, b, c) * cr(a, b, d) < 0 and cr(c, d, a) * cr(c, d, b) < 0
    return sum(1 for s in segs if inter(p0, p1, (s[0], s[1]), (s[2], s[3])))


def stl_outline(z):
    """Part 5 section outline points (model X, Z) at print height z (Y = 14 - z), STL re-centred."""
    import trimesh
    m = trimesh.load(PARTS['part5'][0])
    b = m.bounds
    m.apply_translation([-43.0 - b[0][0], -b[0][1], -43.0 - b[0][2]])   # SolidWorks STL is shifted to positive coords
    s = m.section(plane_origin=[0, 14.0 - z, 0], plane_normal=[0, 1, 0])
    pts = []
    for loop in s.discrete:
        for a, c in zip(loop[:-1], loop[1:]):
            n = max(2, int(np.hypot(*(c - a)[[0, 2]]) / 0.2))
            for t in np.linspace(0, 1, n):
                q = a + (c - a) * t
                pts.append((q[0], q[2]))
    return np.array(pts)


def fit_mapping(segs, outline):
    """Find bed = centre + R(theta) @ (X, Z): Orca's --arrange rotates objects by arbitrary angles about Z."""
    P = np.array([(s[0], s[1]) for s in segs] + [(s[2], s[3]) for s in segs])
    c = (P.max(0) + P.min(0)) / 2                    # the R43 outline sets the box
    Q = P - c
    Q = Q[np.hypot(*Q.T) < 41.0]                     # inner walls carry the orientation information
    Q = Q[::max(1, len(Q) // 400)]
    O = outline[::max(1, len(outline) // 2500)]

    def score(th):
        R = np.array([[math.cos(th), -math.sin(th)], [math.sin(th), math.cos(th)]])
        M = O @ R.T
        return np.median(np.sqrt(((Q[:, None, :] - M[None, :, :]) ** 2).sum(-1)).min(1)), R
    best = min((score(math.radians(a))[0], a) for a in np.arange(0.0, 360.0, 2.0))
    best = min((score(math.radians(a))[0], a) for a in np.arange(best[1] - 2.0, best[1] + 2.0, 0.1))
    sc, R = score(math.radians(best[1]))
    return c, R, sc


# webs to probe: (label, model (X, Z) start inside a cavity, end outside / in the next cavity)
def _radial(X, Z, r_end=43.3):
    r = math.hypot(X, Z)
    return (X - 0.1 * X / r, Z - 0.1 * Z / r), (X / r * r_end, Z / r * r_end)


WEBS = [
    ('USB chamfer end +X (web 1.67)', *_radial(8.25, 40.5)),
    ('USB chamfer end -X (web 1.67)', *_radial(-8.25, 40.5)),
    ('USB chamfer start +X (web 2.4)', *_radial(9.25, 39.5)),
    ('USB PCB-zone side X 9.25, Z 35 (web 5.0)', (9.15, 35.0), (15.0, 35.0)),
    ('switch pin zone -> battery, Z 6.5 (web 1.62)', (27.7, 6.5), (25.9, 6.5)),
    ('switch flange lip, Z 6.0 (web 4.6)', (38.1, 6.0), (43.3 * math.cos(math.asin(6.0 / 43.3)), 6.0)),
    ('ring capacitor -> battery, Z 0 (web 1.7)', (-31.6, 0.0), (-29.9, 0.0)),
]


def perimeter_report(gcode_3mf):
    with zipfile.ZipFile(gcode_3mf) as z:
        g = z.read('Metadata/plate_1.gcode').decode(errors='replace')
    print('\n  Wall lines Orca lays across thin webs (Part 5 printed inverted, z = 14 - Y):')
    for zl in (3.0, 5.0, 8.0):
        segs = wall_segments(g, 'part5', zl)
        if not segs:
            print(f'    z {zl}: no wall segments'); continue
        c, R, sc = fit_mapping(segs, stl_outline(zl))
        print(f'    z {zl:4.1f} (Y {14 - zl:4.1f}): orientation fit median {sc:.3f} mm, rotation {math.degrees(math.atan2(R[1, 0], R[0, 0])):.1f} deg')
        for label, a, b in WEBS:
            pa, pb = c + R @ np.array(a), c + R @ np.array(b)
            print(f'      {label:46s}: {count_crossings(segs, tuple(pa), tuple(pb))} wall lines')


def build():
    os.makedirs(bp.WORK, exist_ok=True)
    stl_names = {}
    for part in PROJ['objects']:
        src, up = PARTS[part]
        dst = f'{part}.stl'
        ext = bp.rotate_to_zup(src, up, os.path.join(bp.WORK, dst))
        stl_names[part] = dst
        print(f'  {part}: Z-up extents {np.round(ext, 2)}')
    proc = os.path.join(bp.WORK, f'{NAME}_process.json')
    bp.write_process(PROJ, proc)
    base = os.path.join(bp.WORK, f'{NAME}.3mf')
    bp.run_orca(['--arrange', '1', '--orient', '0',
                 '--load-settings', f"{os.path.join(bp.PROF, PROJ['machine'])};{proc}",
                 '--load-filaments', os.path.join(bp.PROF, PROJ['filament']),
                 '--export-3mf', base] + list(stl_names.values()), cwd=bp.WORK)
    bp.patch_project(base, PROJ, stl_names)
    final = os.path.join(OUT, f'{NAME}.gcode.3mf')
    bp.run_orca(['--curr-bed-type', 'Textured PEI Plate', '--slice', '0', '--export-3mf', final, base], cwd=bp.WORK)
    r = bp.analyse(final)
    model_t, total_t = times(final)
    print(f'{NAME}: total {total_t} (model {model_t}) | {r["cm3"]} cm3 / {r["g"]} g | '
          f'support blocks {r["support_blocks"]} (top z {r["support_top"]}) -> {final}')
    for obj in sorted(r['obj_zs']):
        print(f'    {obj}: layer heights {layer_heights(r["obj_zs"][obj])}, top z {max(r["obj_zs"][obj])}')
    for part, zc in PROJ['checks'].items():
        own = r['obj_zs'].get(part, set())
        for z in zc:
            print(f'    {part} z={z}: {"OK" if any(abs(v - z) < 1e-3 for v in own) else "not on a layer top"}')
    perimeter_report(final)


if __name__ == '__main__':
    build()
