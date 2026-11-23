"""Build SmartBottle OrcaSlicer print projects headlessly.

Pipeline per project:
  1. rotate the Y-up SolidWorks STLs to Z-up (Orca's --rotate-x crashes, so it is done here)
  2. Orca CLI: load machine/process/filament + STLs, arrange, export a project .3mf (no slicing)
  3. patch Metadata/model_settings.config: per-object settings + layer-height ranges
  4. Orca CLI: slice the patched project -> <name>.gcode.3mf
  5. report print time, filament, and the layer Z values around the critical heights

Usage: python build_print_projects.py [<stl_dir> <out_dir> [project ...]]   (no project names = the PLA set in PROJECTS;
       superseded ASA/TPU projects in ARCHIVED are built only when named)
       defaults: stl_dir = mechanical/cad_models/exports/v4.2, out_dir = mechanical/print.
       Run from a short working dir (e.g. %TEMP%); scratch files go to %TEMP%/sb_print_work.
"""
import json, os, re, subprocess, sys, zipfile
import numpy as np
import trimesh

HERE = os.path.dirname(os.path.abspath(__file__))
MECH = os.path.dirname(HERE)
PROF = os.path.join(MECH, 'print', 'profiles')
ARCH_PROF = os.path.join(MECH, 'archive', 'print', 'profiles')   # superseded ASA/TPU filament profiles
DEFAULT_STL = os.path.join(MECH, 'cad_models', 'exports', 'v4.2')
DEFAULT_OUT = os.path.join(MECH, 'print')
WORK = os.path.join(os.environ.get('TEMP', r'C:\Temp'), 'sb_print_work')
ORCA = r'C:\Program Files\OrcaSlicer\orca-slicer.exe'

# up = CAD axis that must point up on the bed (+1 = +Y, -1 = -Y)
PARTS = {
    'cradle':   ('SmartBottle_v4.2_Part1_Cradle.STL', +1),
    'collar':   ('SmartBottle_v4.2_Part1B_ClampCollar.STL', +1),
    'ring':     ('SmartBottle_v4.2_Part1C_GripRing.STL', +1),
    'tray':     ('SmartBottle_v4.2_Part1D_FloorTray.STL', +1),
    'part4':    ('SmartBottle_v4.2_Part4_MidChassis.STL', +1),
    'part5':    ('SmartBottle_v4.2_Part5_Baseplate.STL', -1),
    'diffuser': ('SmartBottle_v3.0_Part2_DiffuserRing.STL', +1),
    'coupon':   ('SmartBottle_v4.2_TestCoupon_Inserts.STL', 0),     # 0 = already Z-up
    'footring': ('SmartBottle_v4.2_Part5F_FootRing.STL', 0),
    'ring770':  ('SmartBottle_v4.2_TestRing_OD770.STL', 0),
    'ring772':  ('SmartBottle_v4.2_TestRing_OD772.STL', 0),
    'ring774':  ('SmartBottle_v4.2_TestRing_OD774.STL', 0),
    'gcoupon':  ('SmartBottle_v4.2_TestCoupon_Groove.STL', 0),
}

COMMON = {  # project-wide process overrides (custom_parts_dfm.md general rules)
    'wall_loops': '4', 'seam_position': 'back', 'precise_outer_wall': '1',
    'sparse_infill_pattern': 'gyroid', 'sparse_infill_density': '30%',
}

# 2026-10-26 user decision: every printed part is PLA (no ASA on H2S No.14, no TPU on X1C No.01-02).
# PROJECTS = the primary PLA set, built by default. Cradle + collar and test T2-PLA go on the PLA-locked
# H2S No.11-13 (f_pla_h2s.json = Generic PLA @BBL H2S, flattened from the Orca 2.4.2 system profiles; f_pla.json is
# X1C-only). Conditions for the PLA cradle (hard constraints): custom_parts_dfm.md "PLA cradle + collar".
# The TPU parts (1C ring, 1D tray, 5F foot ring, T1 test plate) have no decided PLA replacement yet, so they are
# not in the set (proposal: v4_design_review.md section 12).
# name: printer, filament, process overrides, objects {part: per-object settings}, layer ranges {part: [(z0, z1, h)]}, checks {part: [z]},
#       optional shift {part: (dx, dy)} = move an object after --arrange (mm, bed X/Y)
PROJECTS = {
    'SB_PLA_X1C_insert_coupon': dict(                  # O5: Spredsert pilot choice
        machine='m_x1c.json', process='p_x1c.json', filament='f_pla.json',
        overrides={'curr_bed_type': 'Textured PEI Plate', 'hole_to_polyhole': '1'},
        objects={'coupon': {}}, ranges={}, checks={},
    ),
    'SB_PLA_H2S-11_groove_coupon': dict(               # test T2-PLA: groove seat + finger flex test
        machine='m_h2s.json', process='p_h2s.json', filament='f_pla_h2s.json',
        overrides={'curr_bed_type': 'Textured PEI Plate', 'wall_generator': 'arachne'},
        objects={'gcoupon': {'enable_support': '0', 'brim_type': 'outer_only', 'brim_width': '5'}},
        ranges={}, checks={'gcoupon': [6.2, 9.4, 10.0]},
    ),
    'SB_PLA_H2S-11_cradle_collar': dict(               # Parts 1 + 1B on one plate
        machine='m_h2s.json', process='p_h2s.json', filament='f_pla_h2s.json',
        overrides={'curr_bed_type': 'Textured PEI Plate', 'sparse_infill_density': '35%'},
        objects={
            # tree_strong, not 'default' (= organic): Orca refuses a layer-height range on an object with organic support
            'cradle': {'enable_support': '1', 'support_type': 'tree(auto)', 'support_style': 'tree_strong',
                       'support_threshold_angle': '15',
                       'support_on_build_plate_only': '1', 'support_interface_top_layers': '3',
                       'brim_type': 'outer_only', 'brim_width': '8', 'elefant_foot_compensation': '0.1'},
            'collar': {'enable_support': '0'},
        },
        ranges={'cradle': [(12.4, 13.0, 0.10)]},
        checks={'cradle': [9.0, 12.7, 14.0, 17.0, 45.2, 48.4, 49.0]},   # 45.2..49.0 = CR-1 groove
    ),
    'SB_PLA_X1C_cradle_collar': dict(                  # 2026-11-15: v4.2 collet on one X1C, 3 h slot (target <= 2 h 40)
        machine='m_x1c.json', process='p_x1c.json', filament='f_pla.json',
        overrides={'curr_bed_type': 'Textured PEI Plate', 'sparse_infill_density': '15%', 'wall_loops': '3',
                   'top_shell_layers': '3', 'bottom_shell_layers': '2', 'top_shell_thickness': '0', 'bottom_shell_thickness': '0'},
        objects={
            'cradle': {'enable_support': '1', 'support_type': 'tree(auto)', 'support_style': 'tree_hybrid',
                       'support_threshold_angle': '15', 'support_on_build_plate_only': '1', 'support_interface_top_layers': '2',
                       'brim_type': 'outer_only', 'brim_width': '8', 'elefant_foot_compensation': '0.1'},
            'collar': {'enable_support': '0'},
        },
        ranges={'cradle': [(0.2, 5.0, 0.24), (5.0, 9.0, 0.25), (12.4, 13.0, 0.10)], 'collar': [(10.6, 30.2, 0.28)]},
        checks={'cradle': [5.0, 9.0, 12.7, 14.0, 17.0, 45.2, 48.4, 49.0]},
        # --arrange leaves 2.4 mm between the walls, so the cradle's 8 mm brim would run into the collar's first layer:
        # move the collar 10 mm straight away from the cradle (arranged centres (106.0, 88.0) -> (150.0, 164.1))
        shift={'collar': (5.0, 8.7)},
    ),
    'SB_PLA_X1C_part4': dict(
        machine='m_x1c.json', process='p_x1c.json', filament='f_pla.json',
        overrides={'curr_bed_type': 'Textured PEI Plate', 'hole_to_polyhole': '1'},
        objects={'part4': {}},
        ranges={'part4': [(7.2, 7.8, 0.15)]},
        checks={'part4': [5.0, 5.8, 7.65, 7.8, 8.0, 17.4]},
    ),
    'SB_PLA_X1C_part5_diffuser': dict(
        machine='m_x1c.json', process='p_x1c.json', filament='f_pla.json',
        overrides={'curr_bed_type': 'Textured PEI Plate', 'hole_to_polyhole': '1'},
        objects={'part5': {}, 'diffuser': {'sparse_infill_density': '100%'}},
        ranges={},
        checks={'part5': [4.0, 6.2, 10.5]},
    ),
}

# Superseded by the 2026-10-26 all-PLA decision. Kept so the archived projects in archive/print/ can be
# reproduced; built only when named explicitly (e.g. ... <stl_dir> archive/print SB_ASA_H2S-14_cradle_collar).
# Their filament profiles live in archive/print/profiles/ (absolute path, so os.path.join(PROF, ...) keeps it).
TPU_OVR = {'curr_bed_type': 'Textured PEI Plate', 'wall_generator': 'arachne', 'wall_loops': '4',
           'sparse_infill_density': '100%'}
ARCHIVED = {
    'SB_ASA_H2S-14_cradle_collar': dict(PROJECTS['SB_PLA_H2S-11_cradle_collar'], filament=os.path.join(ARCH_PROF, 'f_asa.json')),
    'SB_ASA_H2S-14_groove_coupon': dict(PROJECTS['SB_PLA_H2S-11_groove_coupon'], filament=os.path.join(ARCH_PROF, 'f_asa.json')),
    'SB_TPU_X1C-01_ring_tray_footring': dict(
        machine='m_x1c.json', process='p_x1c.json', filament=os.path.join(ARCH_PROF, 'f_tpu.json'), overrides=TPU_OVR,
        objects={'ring': {}, 'tray': {}, 'footring': {'wall_loops': '2'}}, ranges={}, checks={},
    ),
    'SB_TPU_X1C-01_liner_testplate': dict(             # test T1: tray + ring OD 77.0 / 77.2 / 77.4
        machine='m_x1c.json', process='p_x1c.json', filament=os.path.join(ARCH_PROF, 'f_tpu.json'), overrides=TPU_OVR,
        objects={'tray': {}, 'ring770': {}, 'ring772': {}, 'ring774': {}}, ranges={}, checks={},
    ),
}
ALL_PROJECTS = {**PROJECTS, **ARCHIVED}


def rotate_to_zup(src, up, dst):
    m = trimesh.load(src)
    if up:
        ang = np.pi / 2 if up > 0 else -np.pi / 2      # +90 about X maps +Y -> +Z
        m.apply_transform(trimesh.transformations.rotation_matrix(ang, [1, 0, 0]))
    m.apply_translation([-m.bounds[0][0], -m.bounds[0][1], -m.bounds[0][2]])
    assert m.is_watertight, src
    m.export(dst)
    return m.extents


def run_orca(args, cwd):
    p = subprocess.run([ORCA] + args, cwd=cwd, capture_output=True, text=True)
    if p.returncode != 0:
        raise RuntimeError(f'orca exit {p.returncode}: {p.stdout[-500:]} {p.stderr[-500:]}')


def write_process(proj, path):
    d = json.load(open(os.path.join(PROF, proj['process']), encoding='utf-8'))
    d.update(COMMON)
    d.update({k: v for k, v in proj['overrides'].items() if k != 'curr_bed_type'})
    d['name'] = d['name'] + ' SmartBottle'
    json.dump(d, open(path, 'w', encoding='utf-8'), indent=1)


def patch_project(path, proj, stl_names):
    """Add per-object settings and layer-height ranges to an Orca project 3mf."""
    with zipfile.ZipFile(path) as z:
        files = {i.filename: z.read(i.filename) for i in z.infolist()}
    ms = files['Metadata/model_settings.config'].decode()
    for part, settings in proj['objects'].items():
        name = stl_names[part]
        m = re.search(r'(<object id="\d+">\s*<metadata key="name" value="%s"/>)' % re.escape(name), ms)
        if not m:
            raise RuntimeError(f'object {name} not found in model_settings')
        extra = ''.join(f'\n    <metadata key="{k}" value="{v}"/>' for k, v in settings.items())
        ms = ms[:m.end()] + extra + ms[m.end():]
    files['Metadata/model_settings.config'] = ms.encode()
    # Layer-height ranges live in their own file; object id = 1-based position of the object in 3D/3dmodel.model
    # (checked 2026-10-26 with test ids: id 1 = collar, id 2 = cradle). The 10-19/10-22 cradle projects carried
    # the 12.4-13.0 range on the collar, not the cradle; analyse() now checks layer tops per object.
    name_by_id = dict(re.findall(r'<object id="(\d+)">\s*<metadata key="name" value="([^"]+)"/>', ms))
    model = files['3D/3dmodel.model'].decode(errors='replace')
    order = [name_by_id[i] for i in re.findall(r'<object id="(\d+)"', model) if i in name_by_id]
    xml = ['<?xml version="1.0" encoding="utf-8"?>', '<objects>']
    for part, rngs in proj['ranges'].items():
        xml.append(f' <object id="{order.index(stl_names[part]) + 1}">')
        for a, b, h in rngs:
            xml += [f'  <range min_z="{a}" max_z="{b}">', '   <option opt_key="extruder">0</option>',
                    f'   <option opt_key="layer_height">{h}</option>', '  </range>']
        xml.append(' </object>')
    xml.append('</objects>')
    if proj['ranges']:
        files['Metadata/layer_config_ranges.xml'] = '\n'.join(xml).encode()
    # Optional 'shift': {part: (dx, dy)} in mm, bed X/Y, added to the arranged position of that object. Orca's --arrange
    # packs objects about 2.4 mm apart and ignores a per-object brim that is patched in afterwards. The build item's
    # objectid equals the object id in model_settings.config; the transform is 3x4, numbers 10/11 = X/Y translation.
    # The slice call runs without --arrange, so the shift is kept.
    if proj.get('shift'):
        id_by_name = {v: k for k, v in name_by_id.items()}
        for part, (dx, dy) in proj['shift'].items():
            oid = id_by_name[stl_names[part]]
            m = re.search(r'<item objectid="%s"[^>]*?transform="([^"]+)"' % oid, model)
            if not m:
                raise RuntimeError(f'build item for {part} (objectid {oid}) not found in 3dmodel.model')
            t = m.group(1).split()
            assert len(t) == 12, t
            t[9], t[10] = f'{float(t[9]) + dx:.6f}', f'{float(t[10]) + dy:.6f}'
            model = model[:m.start(1)] + ' '.join(t) + model[m.end(1):]
        files['3D/3dmodel.model'] = model.encode()
    ps = json.loads(files['Metadata/project_settings.config'])
    if 'curr_bed_type' in proj['overrides']:
        ps['curr_bed_type'] = proj['overrides']['curr_bed_type']
    files['Metadata/project_settings.config'] = json.dumps(ps, indent=4).encode()
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        for k, v in files.items():
            z.writestr(k, v)


def analyse(gcode_3mf):
    with zipfile.ZipFile(gcode_3mf) as z:
        g = z.read('Metadata/plate_1.gcode').decode(errors='replace')
    head = g[:20000]
    t = re.search(r'total estimated time: ([^\n;]+)', head)
    cm3 = re.search(r'filament used \[cm3\] = ([\d.]+)', g)
    grams = re.search(r'filament used \[g\] = ([\d.]+)', g)
    zs = sorted({round(float(x), 3) for x in re.findall(r'^; Z_HEIGHT: ([\d.]+)', g, re.M)})
    # layer tops per object (the plate-level list mixes objects: a range on the wrong object looks fine there)
    obj_zs, z = {}, 0.0
    for line in g.splitlines():
        if line.startswith('; Z_HEIGHT: '):
            z = round(float(line[12:]), 3)
        elif line.startswith('; printing object '):
            obj_zs.setdefault(line[18:].split(' id:')[0].replace('.stl', ''), set()).add(z)
    sup = len(re.findall(r'^; FEATURE: Support', g, re.M))
    # highest layer that contains support extrusion
    sup_z, z = 0.0, 0.0
    for line in g.splitlines():
        if line.startswith('; Z_HEIGHT: '):
            z = float(line[12:])
        elif line.startswith('; FEATURE: Support'):
            sup_z = max(sup_z, z)
    return dict(time=t.group(1).strip() if t else '?', cm3=cm3.group(1) if cm3 else '?',
                g=grams.group(1) if grams else '?', zs=zs, obj_zs=obj_zs, support_blocks=sup, support_top=sup_z)


def main():
    stl_dir = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_STL
    out = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else DEFAULT_OUT
    names = sys.argv[3:] or list(PROJECTS)          # default = the primary PLA set
    os.makedirs(out, exist_ok=True)
    work = WORK; os.makedirs(work, exist_ok=True)   # scratch kept out of the OneDrive tree
    for name in names:
        proj = ALL_PROJECTS[name]
        stl_names = {}
        for part in proj['objects']:
            fn, up = PARTS[part]
            dst = f'{part}.stl'
            ext = rotate_to_zup(os.path.join(stl_dir, fn), up, os.path.join(work, dst))
            stl_names[part] = dst
            print(f'  {part}: Z-up extents {np.round(ext, 2)}')
        proc = os.path.join(work, f'{name}_process.json')
        write_process(proj, proc)
        base = os.path.join(work, f'{name}.3mf')
        run_orca(['--arrange', '1', '--orient', '0',
                  '--load-settings', f"{os.path.join(PROF, proj['machine'])};{proc}",
                  '--load-filaments', os.path.join(PROF, proj['filament']),
                  '--export-3mf', base] + list(stl_names.values()), cwd=work)
        patch_project(base, proj, stl_names)
        final = os.path.join(out, f'{name}.gcode.3mf')
        run_orca(['--curr-bed-type', proj['overrides'].get('curr_bed_type', 'Textured PEI Plate'), '--slice', '0', '--export-3mf', final, base], cwd=work)
        r = analyse(final)
        print(f'{name}: {r["time"]} | {r["cm3"]} cm3 / {r["g"]} g | support blocks {r["support_blocks"]} (top z {r["support_top"]}) -> {final}')
        for part, zc in proj['checks'].items():
            for z in zc:
                own = r['obj_zs'].get(part, set(r['zs']))
                near = sorted(v for v in own if abs(v - z) <= 0.25)
                print(f'    {part} z={z}: {part} layer tops near it {near}')


if __name__ == '__main__':
    main()
