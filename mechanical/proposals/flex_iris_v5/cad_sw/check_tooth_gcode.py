r"""
check_tooth_gcode.py - do the crown tooth tips really get printed? (system python)

Reads the sliced crown project and, per layer below z = 1.0, counts how many of the 120 tooth pitches get extrusion in
the groove band R37.5..41 and how long the extrusion is. Slicers silently drop features narrower than the minimum bead.
"""
import math
import os
import re
import zipfile
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
path = os.path.join(HERE, 'print', 'SB_iris86_crown.gcode.3mf')
with zipfile.ZipFile(path) as z:
    g = z.read('Metadata/plate_1.gcode').decode(errors='replace')
xs, ys, moves, z_now, x, y, e_rel = [], [], [], 0.0, None, None, True
num = re.compile(r'([XYZEF])(-?[\d.]+)')
for line in g.splitlines():
    if line.startswith('; Z_HEIGHT: '):
        z_now = round(float(line[12:]), 3)
        continue
    if z_now > 3.0 and moves:
        break
    if not line.startswith(('G1 ', 'G0 ')):
        continue
    w = dict((a, float(b)) for a, b in num.findall(line))
    nx, ny = w.get('X', x), w.get('Y', y)
    if x is not None and nx is not None and w.get('E', 0) > 0:
        moves.append((z_now, x, y, nx, ny))
        xs += [x, nx]
        ys += [y, ny]
    x, y = nx, ny
# bed position of the part centre from the widest layer: mean of the extents of everything but the brim is awkward, so
# take the centre of the extents of the z = 3.0 layer region (no brim up there)
top = [m for m in moves if m[0] >= 2.0]
cx = (min(min(m[1], m[3]) for m in top) + max(max(m[1], m[3]) for m in top)) / 2
cy = (min(min(m[2], m[4]) for m in top) + max(max(m[2], m[4]) for m in top)) / 2
print(f'part centre on the bed ({cx:.2f}, {cy:.2f})')
layers = defaultdict(lambda: [set(), 0.0])
for z, x0, y0, x1, y1 in moves:
    n = max(1, int(math.hypot(x1 - x0, y1 - y0) / 0.1))
    for i in range(n):
        t = (i + 0.5) / n
        px, py = x0 + (x1 - x0) * t - cx, y0 + (y1 - y0) * t - cy
        r = math.hypot(px, py)
        if 37.5 < r < 41.0:
            layers[z][0].add(int(((math.degrees(math.atan2(py, px)) + 1.5) % 360) // 3))
            layers[z][1] += math.hypot(x1 - x0, y1 - y0) / n
for z in sorted(layers):
    if z <= 1.2:
        print(f'z {z:5.2f}: pitches with extrusion {len(layers[z][0]):3d}/120, extruded length in band {layers[z][1]:7.0f} mm')
