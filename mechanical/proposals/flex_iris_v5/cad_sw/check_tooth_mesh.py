r"""
check_tooth_mesh.py - measures the face-gear mesh from the exported STLs (system python: trimesh, shapely).

Positive control for the SolidWorks interference result: at the locked angle the teeth must not overlap, and half a
pitch away they must. Section planes at Y = 42.5 (mid engagement), crown rotated about the iris axis, lift 0.
Also reports the tooth tip widths, the mean flank gap and the wall left under the M3 pilot.
"""
import math
import os
import numpy as np
import trimesh
from shapely.affinity import rotate
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union

STL = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'stl')
crown = trimesh.load(os.path.join(STL, 'iris86_crown.STL'))
cradle = trimesh.load(os.path.join(STL, 'iris86_cradle.STL'))
print('crown bounds', np.round(crown.bounds, 2).tolist(), 'watertight', crown.is_watertight)
print('cradle bounds', np.round(cradle.bounds, 2).tolist(), 'watertight', cradle.is_watertight)


def section(mesh, y):
    """solid region of the mesh at height y, in plan (x, -z)"""
    sec = mesh.section(plane_origin=[0, y, 0], plane_normal=[0, 1, 0])
    loops = sorted((Polygon([(p[0], -p[2]) for p in d]).buffer(0) for d in sec.discrete), key=lambda q: -q.area)
    region = None
    for q in loops:                                   # even-odd fill of nested loops
        region = q if region is None else region.symmetric_difference(q)
    return region


ring = Point(0, 0).buffer(41.4, 256).difference(Point(0, 0).buffer(37.0, 256))
y = 42.5
a = section(crown, y).intersection(ring)
b = section(cradle, y).intersection(ring)
print(f'teeth at Y{y}: crown {a.area:.1f} mm2, cradle {b.area:.1f} mm2')
for ang in (0.0, 1.5, 3.0, 4.5, 34.5, 67.5):
    o = rotate(a, ang, origin=(0, 0)).intersection(b).area
    print(f'  crown at {ang:5.1f} deg: tooth overlap {o:7.3f} mm2')

# smallest flank gap at the locked angle, around the ring
rot = rotate(a, 1.5, origin=(0, 0))
gaps = [g.distance(rot) for g in list(b.geoms)[:120]]
print(f'locked at Y{y}: flank gap min {min(gaps):.3f}, mean {np.mean(gaps):.3f} mm, cradle tooth pieces {len(b.geoms)}')

# tip widths, measured just inside the tips
for name, m, yt, rng in (('crown', crown, 42.30, (37.0, 41.4)), ('cradle', cradle, 42.70, (37.9, 40.5))):
    s = section(m, yt)
    for r in rng:
        c = Point(0, 0).buffer(r + 0.02, 512).difference(Point(0, 0).buffer(r - 0.02, 512))
        pcs = s.intersection(c)
        L = np.array([p.area / 0.04 for p in getattr(pcs, 'geoms', [pcs])])
        print(f'{name} tip near Y{yt} at R{r}: width mean {np.median(L):.2f} mm over {len(L)} pieces')

# material under the M3 pilot and around the hub
for yy in (39.2, 39.5, 39.8, 41.0):
    s = section(cradle, yy)
    print(f'cradle at Y{yy}: solid at centre {s.contains(Point(0, 0))}, area {s.area:.0f} mm2')
xs = cradle.section(plane_origin=[0, 0, 0], plane_normal=[0, 0, 1]).discrete
ys = sorted({round(float(p[1]), 2) for d in xs for p in d if abs(p[0]) < 0.05})
print('X=0 section heights on the axis:', ys)
