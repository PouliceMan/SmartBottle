"""Printable PLA tumbler that fits the v4.3E crush-rib sleeve (default D 72.0).

Profile (r, z) in mm, z = 0 at the tumbler base. Revolved with trimesh.
Grip zone: the sleeve ribs touch the tumbler 17-29 mm above its base, so the
OD is held constant (= --od) from z = 1 to z = GRIP_TOP, then flares gently.
Usage: python make_tumbler.py --od 72.0 [--od 71.8 ...]
"""
import argparse, math
import numpy as np
import trimesh

WALL = 2.4          # mm, = 6 perimeters of 0.4 nozzle -> solid, watertight wall
FLOOR = 3.0         # mm
HEIGHT = 130.0      # mm
GRIP_TOP = 34.0     # mm, straight OD up to here (sleeve contact 17-29 mm + margin)
FLARE_OD_ADD = 8.0  # mm, OD grows by this from GRIP_TOP to the rim (~2.3 deg, no overhang issue)
CHAMFER = 0.8       # mm, base chamfer against elephant foot
FILLET_R = 4.0      # mm, inner floor fillet (cleanable)


def profile(od):
    ro = od / 2
    rt = ro + FLARE_OD_ADD / 2
    slope = (rt - ro) / (HEIGHT - GRIP_TOP)
    ri = lambda z: (ro + max(0.0, z - GRIP_TOP) * slope) - WALL
    pts = [(0.0, 0.0), (ro - CHAMFER, 0.0), (ro, CHAMFER), (ro, GRIP_TOP), (rt, HEIGHT)]
    # half-round rim
    rim_c = (rt - WALL / 2, HEIGHT)
    for a in np.linspace(0, math.pi, 9)[1:-1]:
        pts.append((rim_c[0] + WALL / 2 * math.cos(a), HEIGHT + WALL / 2 * math.sin(a)))
    pts.append((ri(HEIGHT), HEIGHT))
    pts.append((ri(GRIP_TOP), GRIP_TOP))
    # inner floor fillet (inner wall is straight below GRIP_TOP)
    r_in = ri(0)
    c = (r_in - FILLET_R, FLOOR + FILLET_R)
    for a in np.linspace(0, -math.pi / 2, 10):
        pts.append((c[0] + FILLET_R * math.cos(a), c[1] + FILLET_R * math.sin(a)))
    pts.append((0.0, FLOOR))
    return np.array(pts)


def build(od, outdir):
    prof = profile(od)
    mesh = trimesh.creation.revolve(prof, sections=256)
    if mesh.volume < 0:
        mesh.invert()
    assert mesh.is_watertight, 'mesh not watertight'
    # capacity to the brim: revolve the inner cavity
    cav_prof = []
    ro = od / 2
    for z in np.linspace(FLOOR, HEIGHT, 200):
        cav_prof.append(ro + max(0, z - GRIP_TOP) * (FLARE_OD_ADD / 2) / (HEIGHT - GRIP_TOP) - WALL)
    zs = np.linspace(FLOOR, HEIGHT, 200)
    cap = np.trapezoid(math.pi * np.array(cav_prof) ** 2, zs) / 1000.0  # mL (fillet ignored, ~-1 mL)
    name = f'SB_PLA_tumbler_D{od*10:.0f}.stl'
    mesh.export(f'{outdir}/{name}')
    sec = mesh.section(plane_origin=[0, 0, 23.0], plane_normal=[0, 0, 1])
    od_grip = 2 * np.hypot(sec.vertices[:, 0], sec.vertices[:, 1]).max()
    print(f'{name}: OD@17-29mm {od_grip:.2f} mm, height {mesh.bounds[1][2]:.1f} mm, '
          f'PLA {mesh.volume/1000:.1f} cm3 (~{mesh.volume/1000*1.24:.0f} g solid), capacity ~{cap:.0f} mL, watertight {mesh.is_watertight}')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--od', type=float, action='append', required=True)
    ap.add_argument('--out', default='.')
    a = ap.parse_args()
    for od in a.od:
        build(od, a.out)
