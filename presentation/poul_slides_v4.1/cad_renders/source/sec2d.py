"""Clean 2D section of the SmartBottle v4.1 assembly at X = 0 (through the load cell axis).

Horizontal axis u = -Z (viewer on +X), vertical v = Y (up), mm. Output: HTML/SVG pages for Edge.
Usage: python sec2d.py <mesh_dir> <out_dir>
"""
import json
import pathlib
import sys

import numpy as np
import trimesh
from matplotlib.path import Path as MPath

MESH = pathlib.Path(sys.argv[1])
OUT = pathlib.Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)

# key -> (fill, outline, group)
STYLE = {
    "ClampCollar": ("#2A5486", "#14304F", "upper"),
    "TPU_Liner": ("#AEB8C6", "#6F7C8E", "upper"),
    "Part1_Cradle": ("#1F7FD1", "#0F4F8A", "upper"),
    "LoadCell": ("#D9DEE5", "#6E7784", "cell"),
    "Part4_MidChassis": ("#7B889C", "#3B4555", "lower"),
    "DiffuserRing": ("#F6D78A", "#B88A00", "lower"),
    "WS2812B": ("#F1EEE6", "#9A968C", "lower"),
    "Part5_Baseplate": ("#465062", "#262D38", "lower"),
    "LiPo": ("#C5C9CF", "#6E7784", "elec"),
    "TP4056": ("#2457A8", "#0F2F66", "elec"),
    "HX711": ("#2E8A55", "#155231", "elec"),
    "Qi_Receiver": ("#C27434", "#7A4214", "elec"),
}
ORDER = list(STYLE)  # draw order

FONT = "'Plus Jakarta Sans','Segoe UI',Arial,sans-serif"
INK, MUTED = "#141A26", "#6B7280"
BLUE, SLATE, AMBER, RED, GOLD, GREEN = "#1F7FD1", "#3B4555", "#B5761A", "#D64545", "#A87C00", "#2E8A55"


def load_sections():
    secs = {}
    for line in (MESH / "index.tsv").read_text(encoding="utf-8").splitlines():
        f, label = line.split("\t")[:2]
        key = next((k for k in STYLE if k in label), None)
        if key is None:
            continue
        m = trimesh.load(MESH / f)
        s = m.section(plane_origin=[0, 0, 0], plane_normal=[1, 0, 0])
        if s is None:
            continue
        loops = [np.column_stack([-l[:, 2], l[:, 1]]) for l in s.discrete]  # (u, v)
        secs[key] = loops
    return secs


def inside(loops, pts):
    """Even-odd point-in-section test."""
    c = np.zeros(len(pts), int)
    for l in loops:
        c += MPath(l).contains_points(pts)
    return c % 2 == 1


def anchor(loops, u, v, r=8.0):
    """Nearest point inside the section to the guess (u, v)."""
    if inside(loops, np.array([[u, v]]))[0]:
        return u, v
    g = np.stack(np.meshgrid(np.linspace(u - r, u + r, 241), np.linspace(v - r, v + r, 241)), -1).reshape(-1, 2)
    ok = g[inside(loops, g)]
    if not len(ok):
        raise ValueError(f"no interior point near {u},{v}")
    return tuple(ok[np.argmin(((ok - [u, v]) ** 2).sum(1))])


def path_d(loops, T):
    d = []
    for l in loops:
        p = [T(u, v) for u, v in l]
        d.append("M" + " L".join(f"{x:.2f},{y:.2f}" for x, y in p) + " Z")
    return " ".join(d)


def section_group(secs, T, sw=2.0, gid=None):
    g = [f'<g{" id=" + chr(34) + gid + chr(34) if gid else ""}>']
    for key in ORDER:
        if key not in secs:
            continue
        fill, line, _ = STYLE[key]
        g.append(f'<path d="{path_d(secs[key], T)}" fill="{fill}" fill-rule="evenodd" stroke="{line}" '
                 f'stroke-width="{sw}" stroke-linejoin="round" vector-effect="non-scaling-stroke"/>')
    g.append("</g>")
    return "\n".join(g)


def text(x, y, s, size, fill, weight=600, anchor="start", italic=False):
    it = ' font-style="italic"' if italic else ""
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}"{it}>{s}</text>'


def page(body, W, H):
    return f"""<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@500;600;700;800&display=swap" rel="stylesheet">
<style>html,body{{margin:0;background:#fff}} svg{{display:block}} text{{font-family:{FONT}}}</style></head>
<body><svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
<linearGradient id="tumb" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#CFE6FA" stop-opacity="0.55"/>
<stop offset="1" stop-color="#CFE6FA" stop-opacity="0"/></linearGradient>
<linearGradient id="tumbS" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#8FB4D3" stop-opacity="1"/>
<stop offset="1" stop-color="#8FB4D3" stop-opacity="0"/></linearGradient>
<marker id="dim" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="9" markerHeight="9" orient="auto-start-reverse">
<path d="M0,1 L10,5 L0,9 z" fill="{RED}"/></marker>
<filter id="sh" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="6" stdDeviation="10" flood-color="#0B1B33" flood-opacity="0.18"/></filter>
</defs>
{body}
</svg></body></html>"""


def tumbler(T, top=92.0):
    """Ghost tumbler (generic Ø70, not part of the product) seated on the liner floor."""
    x0, y0 = T(-35, 43.0)
    x1, y1 = T(35, top)
    return (f'<rect x="{x0:.1f}" y="{y1:.1f}" width="{x1 - x0:.1f}" height="{y0 - y1:.1f}" rx="10" fill="url(#tumb)"/>'
            f'<path d="M{x0:.1f},{y1:.1f} V{y0 - 10:.1f} Q{x0:.1f},{y0:.1f} {x0 + 10:.1f},{y0:.1f} H{x1 - 10:.1f} '
            f'Q{x1:.1f},{y0:.1f} {x1:.1f},{y0 - 10:.1f} V{y1:.1f}" fill="none" stroke="url(#tumbS)" stroke-width="4" stroke-dasharray="14 10"/>')


def build(secs, labels=True):
    W, H = 3200, 1800
    s = 17.0                    # px per mm
    cx, base_y = 1600.0, 1640.0
    T = lambda u, v: (cx + u * s, base_y - v * s)
    body = []

    # desk line
    body.append(f'<rect x="{cx - 60 * s}" y="{base_y}" width="{120 * s}" height="10" rx="5" fill="#E4D9C6"/>')
    body.append(tumbler(T))
    tx, ty = T(0, 80)
    body.append(text(tx, ty, "TUMBLER", 38, "#5B8DB8", 800, "middle"))
    body.append(text(tx, ty + 44, "your own cup — not part of the product", 26, "#7DA3C4", 500, "middle"))
    body.append(section_group(secs, T, 2.0, "sec"))

    if not labels:
        return page("\n".join(body), W, H)

    # ---- detail inset: overload stop (live end, +Z side → u < 0) ----
    du, dv = -27.0, 21.8         # centre of detail (mm)
    mag = 5.0
    R = 250
    icx, icy = 400, 1390
    sm = s * mag
    Ti = lambda u, v: (icx + (u - du) * sm, icy - (v - dv) * sm)
    # marker circle on the main view
    mx, my = T(du, dv)
    rr = R / mag
    body.append(f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="{rr:.1f}" fill="none" stroke="{RED}" stroke-width="3"/>')
    body.append(f'<line x1="{mx - rr * 0.7:.1f}" y1="{my + rr * 0.7:.1f}" x2="{icx + R * 0.72:.1f}" y2="{icy - R * 0.69:.1f}" stroke="{RED}" stroke-width="3"/>')
    body.append(f'<clipPath id="ic"><circle cx="{icx}" cy="{icy}" r="{R}"/></clipPath>')
    body.append(f'<g filter="url(#sh)"><circle cx="{icx}" cy="{icy}" r="{R}" fill="#fff"/></g>')
    body.append(f'<g clip-path="url(#ic)">{section_group(secs, Ti, 2.5)}</g>')
    body.append(f'<circle cx="{icx}" cy="{icy}" r="{R}" fill="none" stroke="{RED}" stroke-width="4"/>')
    # gap dimension: cell underside y=22.0, stop top y=21.65
    gx = icx + 40
    _, ya = Ti(0, 22.0)
    _, yb = Ti(0, 21.65)
    body.append(f'<line x1="{gx}" y1="{ya - 70}" x2="{gx}" y2="{ya}" stroke="{RED}" stroke-width="4" marker-end="url(#dim)"/>')
    body.append(f'<line x1="{gx}" y1="{yb + 70}" x2="{gx}" y2="{yb}" stroke="{RED}" stroke-width="4" marker-end="url(#dim)"/>')
    body.append(text(gx + 18, ya - 40, "0.35 mm", 40, RED, 800))
    body.append(text(icx, icy + R + 58, "DETAIL A · overload stop (5 : 1)", 30, RED, 800, "middle"))
    body.append(text(icx, icy + R + 94, "beam bottoms out before it overstrains", 25, MUTED, 500, "middle"))

    # ---- callouts ----
    guess = {  # part, z, y (mm); u = -z, so +Z lands on the left
        "collar": ("ClampCollar", 41.5, 66), "fingers": ("Part1_Cradle", 37.5, 62), "skirt": ("Part1_Cradle", 42.3, 27),
        "cell": ("LoadCell", 12, 30), "tp4056": ("TP4056", 27, 9.7), "lipo": ("LiPo", -4, 8.5),
        "liner": ("TPU_Liner", -37.5, 58), "cradle": ("Part1_Cradle", -24, 40), "fixed": ("Part4_MidChassis", -32, 20),
        "diffuser": ("DiffuserRing", -41.5, 18.3), "chassis": ("Part4_MidChassis", -38, 30),
        "hx711": ("HX711", -24, 12), "base": ("Part5_Baseplate", -41, 6), "qi": ("Qi_Receiver", -14, 0.9),
    }
    A = {}
    for k, (part, u, v) in guess.items():
        # guesses given as (z, y); convert to u = -z
        A[k] = T(*anchor(secs[part], -u, v))
    left = [("collar", "Clamp collar", "twist to lock", BLUE), ("fingers", "12-finger collet", "20° cone · P3 thread", BLUE),
            ("skirt", "Drip skirt", "overlaps the chassis", BLUE), ("cell", "1 kg load cell", "VLT-LCS002", AMBER),
            ("tp4056", "TP4056 charger", "USB-C", SLATE)]
    right = [("liner", "TPU liner", "grips the tumbler", BLUE), ("cradle", "Cradle floor", "floating upper body", BLUE),
             ("chassis", "Mid-chassis", "static lower body", SLATE), ("fixed", "Fixed-end pedestal", "M5 to chassis", SLATE),
             ("diffuser", "Diffuser + 24-LED ring", "45° downlight halo", GOLD), ("hx711", "HX711 ADC", "24-bit", GREEN),
             ("lipo", "LiPo 1000 mAh", "TW102050", SLATE), ("base", "Baseplate", "PLA", SLATE), ("qi", "Qi RX coil", "wireless charging", "#9A5520")]

    def column(items, side, top, bot):
        items = sorted(items, key=lambda t: A[t[0]][1])
        n = len(items)
        for i, (k, t, sub, c) in enumerate(items):
            px, py = A[k]
            ly = top + i * (bot - top) / max(n - 1, 1)
            if side == "L":
                tx, anc, x1, x2 = 700, "end", 724, 800
            else:
                tx, anc, x1, x2 = 2500, "start", 2476, 2400
            body.append(f'<polyline points="{x1},{ly - 12} {x2},{ly - 12} {px:.1f},{py:.1f}" fill="none" stroke="{c}" stroke-width="3" stroke-linejoin="round"/>')
            body.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="9" fill="#fff" stroke="{c}" stroke-width="5"/>')
            body.append(text(tx, ly, t, 40, c, 700, anc))
            body.append(text(tx, ly + 40, sub, 28, MUTED, 500, anc))

    column(left, "L", 330, 1010)
    column(right, "R", 330, 1640)

    # legend (top)
    items = [("#1F7FD1", "Floating upper body"), ("#7B889C", "Static lower body"), ("#D9DEE5", "Load cell"), ("#2E8A55", "Electronics")]
    x = 60
    for c, lab in items:
        body.append(f'<rect x="{x}" y="58" width="34" height="34" rx="7" fill="{c}" stroke="#00000022"/>')
        body.append(text(x + 48, 86, lab, 30, INK, 600))
        x += 48 + len(lab) * 17 + 70
    body.append(text(3140, 86, "Section A–A through the load-cell axis · CAD v4.1", 28, MUTED, 500, "end", True))
    return page("\n".join(body), W, H)


if __name__ == "__main__":
    secs = load_sections()
    (OUT / "section2d_annotated.html").write_text(build(secs, True), encoding="utf-8")
    (OUT / "section2d_clean.html").write_text(build(secs, False), encoding="utf-8")
    print("ok", sorted(secs))
