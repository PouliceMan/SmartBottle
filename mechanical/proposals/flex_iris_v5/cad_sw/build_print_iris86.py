r"""
build_print_iris86.py - overhang check and OrcaSlicer projects for the O86 iris (system python with trimesh).

Reuses the pipeline of mechanical/scripts/build_print_projects.py (rotate to Z-up, Orca export, per-object patch with
layer ranges, slice, G-code analysis). Those scripts and their output are not changed; output goes to ./print/.

Usage (short working dir):  python build_print_iris86.py [check] [coupon crown cradle small]     (no args = all)
"""
import json
import os
import shutil
import sys

import numpy as np
import trimesh

HERE = os.path.dirname(os.path.abspath(__file__))
MECH = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(MECH, 'scripts'))
import build_print_projects as bp                     # noqa: E402
import build_print_projects_v4_3E as e43              # noqa: E402

STL = os.path.join(HERE, 'stl')
OUT = os.path.join(HERE, 'print')
H2S = dict(machine='m_h2s.json', process='p_h2s.json', filament='f_pla_h2s.json')
BED = {'curr_bed_type': 'Textured PEI Plate'}

# part: (STL, CAD axis pointing up on the bed; +1 = +Y, -1 = -Y)
PARTS = {
    'crown':  (os.path.join(STL, 'iris86_crown.STL'), +1),   # floor on the bed, teeth tips on the first layer
    'cradle': (os.path.join(STL, 'iris86_cradle.STL'), +1),  # as the v4.3E cradle
    'plate':  (os.path.join(STL, 'iris86_plate.STL'), -1),   # tumbler face on the bed
    'stick':  (os.path.join(STL, 'iris86_stick.STL'), -1),   # top edge on the bed, feet up: bending stays along the layers
    'bridge': (os.path.join(STL, 'iris86_bridge.STL'), +1),  # underside on the bed, foot pockets up
    'pin':    (os.path.join(STL, 'iris86_pin.STL'), +1),     # spare, only if no O3 dowels are at hand
}
# ring coupons cut from the real parts in SolidWorks (export_coupons.py)
PARTS['coupon_crown'] = (os.path.join(STL, 'iris86_coupon_crown.STL'), +1)
PARTS['coupon_cradle'] = (os.path.join(STL, 'iris86_coupon_cradle.STL'), +1)
FLOOR_Z = 3.25            # crown floor top above the bed
TOOTH = (0.0, 1.0, 0.08)  # crown: fine layers over the teeth, first layer included
CR_TOOTH = (19.92, 20.92, 0.08)    # cradle: z = Y - 22; root Y42 = z20
CRADLE_OBJ = {'enable_support': '1', 'support_type': 'tree(auto)', 'support_style': 'tree_strong',
              'support_threshold_angle': '15', 'support_on_build_plate_only': '1', 'support_interface_top_layers': '3',
              'wall_loops': '3', 'brim_type': 'outer_only', 'brim_width': '8', 'elefant_foot_compensation': '0.1'}
CROWN_OBJ = {'wall_loops': '4', 'sparse_infill_density': '100%', 'enable_support': '0', 'brim_type': 'outer_only',
             'brim_width': '4', 'elefant_foot_compensation': '0'}     # compensation would remove the tooth tips
THIN = {'wall_loops': '4', 'sparse_infill_density': '100%', 'enable_support': '0'}
PROJECTS = {
    'coupon': ('SB_iris86_tooth_coupon', dict(H2S, overrides=dict(BED, initial_layer_print_height='0.12', wall_generator='arachne'),
        objects={'coupon_crown': CROWN_OBJ, 'coupon_cradle': {**THIN, 'brim_type': 'outer_only', 'brim_width': '4'}},
        ranges={'coupon_crown': [TOOTH], 'coupon_cradle': [(1.92, 2.92, 0.08)]}, checks={'coupon_cradle': [2.0, 2.72]})),
    'crown': ('SB_iris86_crown', dict(H2S, overrides=dict(BED, initial_layer_print_height='0.12', wall_generator='arachne'),
        objects={'crown': CROWN_OBJ}, ranges={'crown': [TOOTH]}, checks={'crown': [FLOOR_Z]})),
    'cradle': ('SB_iris86_cradle', dict(H2S, overrides=dict(BED, sparse_infill_density='15%'),
        objects={'cradle': CRADLE_OBJ}, ranges={'cradle': [(12.4, 13.0, 0.10), CR_TOOTH]},
        checks={'cradle': [12.7, 17.0, 20.0, 20.72, 24.7, 26.2, 28.0]})),
    'small': ('SB_iris86_plate_sticks_bridges', dict(H2S, overrides=dict(BED, wall_generator='arachne'),
        objects={'plate': {**THIN, 'elefant_foot_compensation': '0.1'},
                 **{f'stick{i}': {**THIN, 'brim_type': 'outer_only', 'brim_width': '6'} for i in range(1, 5)},
                 **{f'bridge{i}': THIN for i in range(1, 5)}},
        ranges={}, checks={})),
}
for i in range(1, 5):
    PARTS[f'stick{i}'] = PARTS['stick']
    PARTS[f'bridge{i}'] = PARTS['bridge']


def zup(part):
    src, up = PARTS[part]
    m = trimesh.load(src)
    ang = np.pi / 2 if up > 0 else -np.pi / 2
    m.apply_transform(trimesh.transformations.rotation_matrix(ang, [1, 0, 0]))
    m.apply_translation(-m.bounds[0])
    return m


def overhang(part, limit=45.0):
    """downward faces steeper than limit from vertical, off the bed: area and height bands. Flat roofs are listed apart,
    because those are bridges (or need support)."""
    m = zup(part)
    n, a = m.face_normals, m.area_faces
    zc = m.triangles_center[:, 2]
    down = n[:, 2] < -np.cos(np.radians(90 - limit)) - 1e-6
    off = zc > 0.15
    flat = n[:, 2] < -0.999
    bands = {}
    for z, area, fl in zip(zc[down & off], a[down & off], flat[down & off]):
        key = (round(float(z), 1), bool(fl))
        bands[key] = bands.get(key, 0.0) + float(area)
    return dict(part=part, extents=np.round(m.extents, 2).tolist(), watertight=bool(m.is_watertight),
                volume=round(float(m.volume), 0),
                flat_roofs={k[0]: round(v, 1) for k, v in sorted(bands.items()) if k[1] and v > 0.5},
                steep_area=round(sum(v for k, v in bands.items() if not k[1]), 1))


def build(name, proj):
    e43.PARTS.update(PARTS)
    short = os.path.join(bp.WORK, 'out')     # Orca refuses the long project path: slice here, then copy
    os.makedirs(short, exist_ok=True)
    e43.OUT = short
    r = e43.build(name, proj)
    shutil.copy2(os.path.join(short, f'{name}.gcode.3mf'), OUT)
    return r


def main():
    os.makedirs(bp.WORK, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    want = sys.argv[1:] or ['check', 'coupon', 'crown', 'cradle', 'small']
    if 'check' in want:
        res = [overhang(p) for p in ('crown', 'cradle', 'plate', 'stick', 'bridge', 'pin')]
        for r in res:
            print(r)
        json.dump(res, open(os.path.join(OUT, 'overhang_check.json'), 'w'), indent=1)
    for key in want:
        if key in PROJECTS:
            name, proj = PROJECTS[key]
            build(name, proj)


if __name__ == '__main__':
    main()
