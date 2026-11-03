"""Presentation renders of the SmartBottle v4.1 assembly (meshes from fc_tess.py).

Coordinates: Y up (mm), load cell along Z. Usage: python render.py <mesh_dir> <out_dir> [view ...]
"""
import sys
import pathlib
import numpy as np
import pyvista as pv

MESH = pathlib.Path(sys.argv[1])
OUT = pathlib.Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)
VIEWS = sys.argv[3:] or ["hero", "section", "exploded", "collet", "base"]

# name -> (color, opacity, group, specular)
STYLE = {
    "Part5_Baseplate": ("#3E4757", 1.0, "lower", 0.2),
    "WS2812B": ("#F4F1EA", 1.0, "lower", 0.1),
    "DiffuserRing": ("#F7DC8E", 1.0, "lower", 0.1),
    "Part4_MidChassis": ("#7B889C", 1.0, "lower", 0.2),
    "LoadCell": ("#DDE2E8", 1.0, "cell", 0.8),
    "Part1_Cradle": ("#1F7FD1", 1.0, "upper", 0.3),
    "TPU_Liner": ("#C9CED6", 1.0, "upper", 0.1),
    "ClampCollar": ("#2A5486", 1.0, "upper", 0.3),
    "LiPo": ("#B9BDC4", 1.0, "elec", 0.5),
    "TP4056": ("#1F4E99", 1.0, "elec", 0.3),
    "HX711": ("#2E7D4F", 1.0, "elec", 0.3),
    "Qi_Receiver": ("#B8682E", 1.0, "elec", 0.6),
    "ESP32": ("#2A2E35", 1.0, "elec", 0.3),
    "MPU6050": ("#2C5AA0", 1.0, "elec", 0.3),
}


def load():
    parts = []
    for line in (MESH / "index.tsv").read_text(encoding="utf-8").splitlines():
        f, label = line.split("\t")[:2]
        key = next(k for k in STYLE if k in label)
        m = pv.read(str(MESH / f)).clean()
        m = m.compute_normals(split_vertices=True, feature_angle=35, auto_orient_normals=True)
        parts.append((key, m))
    return parts


def tumbler(height=45.0):
    """Ghost tumbler: Ø70 body seated on the cradle floor (assumed generic, not a measured cup)."""
    outer = pv.Cylinder(center=(0, 42 + height / 2, 0), direction=(0, 1, 0), radius=35.0, height=height, resolution=180, capping=True)
    return outer.triangulate().compute_normals(split_vertices=True, feature_angle=35)


def plotter(w=3000, h=3000):
    p = pv.Plotter(off_screen=True, window_size=(w, h), lighting="none")
    p.set_background("white")
    p.add_light(pv.Light(position=(250, 400, 300), focal_point=(0, 30, 0), intensity=0.85))
    p.add_light(pv.Light(position=(-300, 200, 150), focal_point=(0, 30, 0), intensity=0.35))
    p.add_light(pv.Light(position=(0, 150, -400), focal_point=(0, 30, 0), intensity=0.25))
    p.add_light(pv.Light(light_type="headlight", intensity=0.25))
    return p


def add(p, mesh, key, color=None, opacity=None, **kw):
    c, o, _, spec = STYLE[key]
    p.add_mesh(mesh, color=color or c, opacity=o if opacity is None else opacity, smooth_shading=True,
               specular=spec, specular_power=25, ambient=0.18, diffuse=0.85, **kw)


def project(p, pts):
    import vtk
    c = vtk.vtkCoordinate()
    c.SetCoordinateSystemToWorld()
    h = p.window_size[1]
    out = {}
    for k, xyz in pts.items():
        c.SetValue(*xyz)
        x, y = c.GetComputedDoubleDisplayValue(p.renderer)
        out[k] = (x, h - y)
    return out


def finish(p, name, cam_pos, focal, up=(0, 1, 0), zoom=1.0, ssao=True, anchors=None):
    d = np.asarray(cam_pos, float) - np.asarray(focal, float)
    d /= np.linalg.norm(d)
    p.camera.view_angle = 22
    p.camera_position = [tuple(np.asarray(focal) + d * 1000), focal, up]
    p.reset_camera()
    p.camera.focal_point = focal
    p.camera.position = tuple(np.asarray(focal) + d * p.camera.distance)
    p.camera.zoom(zoom)
    proj = project(p, anchors) if anchors else None
    if ssao:
        p.enable_ssao(radius=4, bias=0.6, kernel_size=128, blur=True)
    p.enable_anti_aliasing("ssaa")
    path = OUT / f"{name}.png"
    p.screenshot(str(path), transparent_background=False)
    p.close()
    x0, y0 = autocrop(path)
    if proj:
        import json
        # screenshot may be scaled vs window size
        from PIL import Image
        json.dump({k: [v[0] - x0, v[1] - y0] for k, v in proj.items()}, open(OUT / f"{name}.json", "w"), indent=1)
    print("wrote", path)


def autocrop(path, margin=40):
    from PIL import Image
    im = Image.open(path).convert("RGB")
    a = np.asarray(im).astype(int)
    mask = (255 * 3 - a.sum(axis=2)) > 12
    ys, xs = np.nonzero(mask)
    x0, x1 = max(xs.min() - margin, 0), min(xs.max() + margin, im.width)
    y0, y1 = max(ys.min() - margin, 0), min(ys.max() + margin, im.height)
    im.crop((x0, y0, x1, y1)).save(path)
    return x0, y0


def cut(mesh, normal=(-1, 0, 0), origin=(0, 0, 0)):
    """Half-section with capped faces (meshes are closed solids)."""
    try:
        c = mesh.clip_closed_surface(normal=normal, origin=origin)
        if c.n_points:
            return c.compute_normals(split_vertices=True, feature_angle=35)
    except Exception:
        pass
    return mesh.clip(normal=normal, origin=origin)


def view_hero(parts):
    p = plotter()
    for key, m in parts:
        add(p, m, key)
    add(p, tumbler(), "TPU_Liner", color="#BFE0FA", opacity=0.18)
    finish(p, "CAD_hero_iso", (190, 150, 230), (0, 50, 0), zoom=1.15)


def view_section(parts, show_tumbler=True):
    """Section through the load cell (plane X = 0, keep +X half... viewer looks from +X)."""
    p = plotter()
    for key, m in parts:
        if key in ("Qi_Receiver",):
            add(p, cut(m, normal=(1, 0, 0)), key)
            continue
        add(p, cut(m, normal=(1, 0, 0)), key)
    # view from -X, slightly above and in front -> shows cut faces in depth
    finish(p, "CAD_section_loadcell", (250, 110, 140), (0, 42, 0), zoom=1.15, anchors=SECTION_ANCHORS)


def view_section_flat(parts):
    """Orthographic straight-on section, ideal for callouts."""
    p = plotter(2600, 1700)
    for key, m in parts:
        add(p, cut(m, normal=(1, 0, 0)), key)
    add(p, cut(tumbler(), normal=(1, 0, 0)), "TPU_Liner", color="#BFE0FA", opacity=0.25)
    p.enable_parallel_projection()
    p.camera_position = [(400, 50, 0), (0, 50, 0), (0, 1, 0)]
    p.camera.parallel_scale = 62
    p.enable_anti_aliasing("ssaa")
    path = OUT / "CAD_section_flat.png"
    p.screenshot(str(path))
    p.close()
    print("wrote", path)


SECTION_ANCHORS = {  # points on the X = 0 cut face (mm)
    "collar": (0, 70, -41.5), "fingers": (0, 62, 37.2), "liner": (0, 55, -37.4), "cradle": (0, 40.5, -10),
    "skirt": (0, 26, 42.3), "cell": (0, 28.3, -5), "stop": (0, 20.5, 26), "fixed": (0, 25, -32),
    "diffuser": (0, 18.3, -41), "hx711": (0, 12, -24), "lipo": (0, 8.5, 0), "tp4056": (0, 9.7, 30),
    "chassis": (0, 16, -38.3), "base": (0, 6, -40), "qi": (0, 0.9, 12),
}

EXPLODE = {  # extra Y offset (mm) per key
    "Qi_Receiver": -18, "Part5_Baseplate": 0, "LiPo": 0, "TP4056": 0, "HX711": 0,
    "WS2812B": 12, "DiffuserRing": 24, "Part4_MidChassis": 40, "ESP32": 40, "MPU6050": 40,
    "LoadCell": 72, "Part1_Cradle": 100, "TPU_Liner": 148, "ClampCollar": 190,
}


def view_exploded(parts):
    p = plotter(2400, 3600)
    for key, m in parts:
        mm = m.translate((0, EXPLODE[key], 0), inplace=False)
        add(p, mm, key)
    # assembly axis
    yc = {"ClampCollar": 63.25, "TPU_Liner": 57, "Part1_Cradle": 47, "LoadCell": 28.35, "Part4_MidChassis": 26,
          "DiffuserRing": 18.3, "WS2812B": 15.4, "Part5_Baseplate": 7, "Qi_Receiver": 0.9}
    anchors = {k: (0, v + EXPLODE[k], 0) for k, v in yc.items()}
    finish(p, "CAD_exploded", (330, 260, 380), (0, 110, 0), zoom=1.1, anchors=anchors)


def view_collet(parts):
    p = plotter()
    for key, m in parts:
        if STYLE[key][2] != "upper":
            continue
        add(p, cut(m, normal=(1, 0, 0)), key)
    finish(p, "CAD_collet_section", (200, 130, 150), (0, 58, 0), zoom=1.15)


def view_collet_close(parts):
    p = plotter()
    for key, m in parts:
        if STYLE[key][2] != "upper":
            continue
        add(p, cut(m, normal=(1, 0, 0)), key)
    p.camera.view_angle = 22
    focal = (0, 58, 36)
    d = np.array([1.0, 0.35, 0.55]); d /= np.linalg.norm(d)
    p.camera_position = [tuple(np.array(focal) + d * 120), focal, (0, 1, 0)]
    p.enable_ssao(radius=2, bias=0.5, kernel_size=128, blur=True)
    p.enable_anti_aliasing("ssaa")
    path = OUT / "CAD_collet_closeup.png"
    p.screenshot(str(path))
    p.close()
    print("wrote", path)


def view_base(parts):
    """Lower body only, cradle removed: electronics + load cell + overload stop visible."""
    p = plotter()
    for key, m in parts:
        if STYLE[key][2] == "upper":
            continue
        add(p, m, key)
    finish(p, "CAD_lower_body", (150, 190, 170), (0, 20, 0), zoom=1.15)


if __name__ == "__main__":
    parts = load()
    for v in VIEWS:
        {"hero": view_hero, "section": view_section, "flat": view_section_flat, "exploded": view_exploded,
         "collet": view_collet, "close": view_collet_close, "base": view_base}[v](parts)
