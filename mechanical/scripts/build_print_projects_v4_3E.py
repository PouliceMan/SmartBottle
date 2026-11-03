"""Concept E print plates for 2026-10-28 (3 x Bambu Lab H2S No.11-13, PLA, <= 3 h per printer).

Reuses the v4.2 pipeline functions from build_print_projects.py (rotate to Z-up, Orca export, per-object patch incl.
layer-height ranges, slice, G-code analysis); that script and its v4.2 projects are left untouched.

  Plate A  SB_PLA_H2S-A_cradleE              concept E cradle (boss face z 12.70 on a layer top: 12.4-13.0 @0.10 range ON THE CRADLE)
  Plate B  SB_PLA_H2S-B_part5_diffuser_coupon_gauge1  Part 5 + diffuser (v4.2) + insert coupon (O5) + gauge rings D70.0..71.5
  Plate C  SB_PLA_H2S-C_part4_sleeve_gauge    Part 4 (stop face 7.65 range) + sleeve D72.0 + gauge rings D72.0..74.0
  Sleeve   SB_PLA_H2S_sleeve_D<od>            sleeve alone (one-command rebuild: build_smartbottle_v4_3E.py --tumbler-od X)

Usage (system python with trimesh, from a short working dir):
    python build_print_projects_v4_3E.py                 plates A, B, C
    python build_print_projects_v4_3E.py A C             selected plates
    python build_print_projects_v4_3E.py --sleeve 71.4   sleeve-only project for that tumbler OD
"""
import os, re, sys, zipfile
import numpy as np

import build_print_projects as bp

MECH = bp.MECH
V42 = os.path.join(MECH, 'cad_models', 'exports', 'v4.2')
V43 = os.path.join(MECH, 'cad_models', 'exports', 'v4.3E')
OUT = os.path.join(MECH, 'print')
H2S = dict(machine='m_h2s.json', process='p_h2s.json', filament='f_pla_h2s.json')
GAUGE = [70.0 + 0.5 * i for i in range(9)]

PARTS = {
    'cradleE':  (os.path.join(V43, 'SmartBottle_v4.3E_Part1_Cradle.STL'), +1),
    'part4':    (os.path.join(V42, 'SmartBottle_v4.2_Part4_MidChassis.STL'), +1),
    'part5':    (os.path.join(V42, 'SmartBottle_v4.2_Part5_Baseplate.STL'), -1),
    'diffuser': (os.path.join(V42, 'SmartBottle_v3.0_Part2_DiffuserRing.STL'), +1),
    'coupon':   (os.path.join(V42, 'SmartBottle_v4.2_TestCoupon_Inserts.STL'), 0),
}


def sleeve_part(od):
    tag = f'D{int(round(od * 10))}'
    PARTS[f'sleeve{tag}'] = (os.path.join(V43, f'SmartBottle_v4.3E_Sleeve_{tag}.STL'), +1)
    return f'sleeve{tag}'


for _d in GAUGE:
    PARTS[f'g{int(round(_d * 10))}'] = (os.path.join(V43, f'SmartBottle_v4.3E_Gauge_D{int(round(_d * 10))}.STL'), +1)

RING = {'wall_loops': '4', 'sparse_infill_density': '100%', 'enable_support': '0'}   # 1.6 walls = 4 perimeters
PLATES = {
    'A': ('SB_PLA_H2S-A_cradleE', dict(H2S,
        overrides={'curr_bed_type': 'Textured PEI Plate', 'sparse_infill_density': '15%'},   # speed lever 2 (was 35 % in v4.2)
        objects={'cradleE': {'enable_support': '1', 'support_type': 'tree(auto)', 'support_style': 'tree_strong',
                             'support_threshold_angle': '15', 'support_on_build_plate_only': '1',
                             'support_interface_top_layers': '3', 'wall_loops': '3',   # speed lever 3: 3 loops on the 3.5 cup wall (+ infill)
                             'brim_type': 'outer_only', 'brim_width': '8',
                             'elefant_foot_compensation': '0.1'}},
        ranges={'cradleE': [(12.4, 13.0, 0.10), (23.4, 50.0, 0.28)]},   # 0.28 on the plain cup wall above the pocket ceiling (speed lever 1)
        checks={'cradleE': [5.0, 9.0, 12.7, 14.0, 17.0, 20.0, 23.4, 50.0]})),
    # B and C share hole settings (polyholes + Arachne) so the insert-coupon result transfers to Part 4 (custom_parts_dfm.md 1.2)
    'B': ('SB_PLA_H2S-B_part5_diffuser_coupon_gauge1', dict(H2S,
        overrides={'curr_bed_type': 'Textured PEI Plate', 'hole_to_polyhole': '1', 'wall_generator': 'arachne'},
        # speed lever 3 (move parts): gauge rings D70.0..71.5 ride on plate B, which has the time margin
        objects={'part5': {}, 'diffuser': {'sparse_infill_density': '100%'}, 'coupon': {},
                 **{f'g{int(round(d * 10))}': dict(RING) for d in GAUGE[:4]}},
        ranges={}, checks={'part5': [4.0, 6.2, 10.5]})),
    'C': ('SB_PLA_H2S-C_part4_sleeve_gauge', dict(H2S,
        overrides={'curr_bed_type': 'Textured PEI Plate', 'hole_to_polyhole': '1', 'wall_generator': 'arachne'},
        objects={'part4': {}, sleeve_part(72.0): {**RING, 'elefant_foot_compensation': '0.15'},
                 **{f'g{int(round(d * 10))}': dict(RING) for d in GAUGE[4:]}},
        ranges={'part4': [(7.2, 7.8, 0.15)]},
        checks={'part4': [5.0, 5.8, 7.65, 7.8, 8.0, 17.4], 'sleeveD720': [1.2, 3.0, 29.8]})),
}


def sleeve_project(od):
    part = sleeve_part(od)
    return (f'SB_PLA_H2S_sleeve_D{int(round(od * 10))}', dict(H2S,
        overrides={'curr_bed_type': 'Textured PEI Plate', 'wall_generator': 'arachne'},
        objects={part: {**RING, 'elefant_foot_compensation': '0.15'}}, ranges={}, checks={part: [1.2, 3.0, 29.8]}))


def times(gcode_3mf):
    with zipfile.ZipFile(gcode_3mf) as z:
        g = z.read('Metadata/plate_1.gcode').decode(errors='replace')
    head = g[:20000]
    model = re.search(r'model printing time: ([^;\n]+)', head)
    total = re.search(r'total estimated time: ([^;\n]+)', head)
    return (model.group(1).strip() if model else '?'), (total.group(1).strip() if total else '?')


def layer_heights(zs):
    """Distinct layer thicknesses of one object, from its sorted layer tops."""
    zs = sorted(zs)
    d = [round(b - a, 3) for a, b in zip([0.0] + zs, zs)]
    return sorted({h for h in d if d.count(h) >= 3})      # drops the odd support-layer offsets mixed into the object list


def build(name, proj):
    os.makedirs(bp.WORK, exist_ok=True)
    stl_names = {}
    for part in proj['objects']:
        src, up = PARTS[part]
        dst = f'{part}.stl'
        ext = bp.rotate_to_zup(src, up, os.path.join(bp.WORK, dst))
        stl_names[part] = dst
        print(f'  {part}: Z-up extents {np.round(ext, 2)}')
    proc = os.path.join(bp.WORK, f'{name}_process.json')
    bp.write_process(proj, proc)
    base = os.path.join(bp.WORK, f'{name}.3mf')
    bp.run_orca(['--arrange', '1', '--orient', '0',
                 '--load-settings', f"{os.path.join(bp.PROF, proj['machine'])};{proc}",
                 '--load-filaments', os.path.join(bp.PROF, proj['filament']),
                 '--export-3mf', base] + list(stl_names.values()), cwd=bp.WORK)
    bp.patch_project(base, proj, stl_names)
    final = os.path.join(OUT, f'{name}.gcode.3mf')
    bp.run_orca(['--curr-bed-type', proj['overrides'].get('curr_bed_type', 'Textured PEI Plate'),
                 '--slice', '0', '--export-3mf', final, base], cwd=bp.WORK)
    r = bp.analyse(final)
    model_t, total_t = times(final)
    print(f'{name}: total {total_t} (model {model_t}) | {r["cm3"]} cm3 / {r["g"]} g | '
          f'support blocks {r["support_blocks"]} (top z {r["support_top"]}) -> {final}')
    for obj in sorted(r['obj_zs']):
        print(f'    {obj}: layer heights {layer_heights(r["obj_zs"][obj])}, top z {max(r["obj_zs"][obj])}')
    for part, zc in proj['checks'].items():
        own = r['obj_zs'].get(part)
        if own is None:
            print(f'    [!] {part}: no "; printing object" block found'); continue
        for z in zc:
            near = sorted(v for v in own if abs(v - z) <= 0.25)
            print(f'    {part} z={z}: layer tops near it {near} {"OK" if any(abs(v - z) < 1e-3 for v in own) else "NOT ON A LAYER TOP"}')
    return r


def main():
    args = sys.argv[1:]
    if args[:1] == ['--sleeve']:
        build(*sleeve_project(float(args[1])))
        return
    for key in (args or list(PLATES)):
        name, proj = PLATES[key.upper()]
        build(name, proj)


if __name__ == '__main__':
    main()
