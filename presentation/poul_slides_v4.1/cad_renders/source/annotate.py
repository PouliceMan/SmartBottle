"""Annotated section: CAD render + callouts (HTML, rendered by Edge)."""
import json, sys, pathlib
from PIL import Image
out = pathlib.Path("out")
img = Image.open(out / "CAD_section_loadcell.png")
A = json.load(open(out / "CAD_section_loadcell.json"))
H_IMG = 1500
k = H_IMG / img.height
W_IMG = img.width * k
W, H = 3000, 1640
X0, Y0 = (W - W_IMG) / 2, 70
BLUE, SLATE, AMBER, RED, GOLD, INK, MUTED = "#1F7FD1", "#3B4555", "#C9861C", "#D64545", "#B88A00", "#141A26", "#6B7280"
L = [("fingers", "12-finger collet", "20° cone · P3 thread", BLUE), ("skirt", "Drip skirt", "overlaps the chassis", BLUE),
     ("cell", "1 kg load cell", "VLT-LCS002", AMBER), ("stop", "Overload stop", "0.35 mm under live end", RED),
     ("tp4056", "TP4056 charger", "USB-C", SLATE), ("qi", "Qi RX coil", "wireless charging", SLATE)]
R = [("collar", "Clamp collar", "twist to lock", BLUE), ("liner", "TPU liner", "grips the tumbler", BLUE),
     ("cradle", "Cradle floor", "floating upper body", BLUE), ("fixed", "Fixed end", "M5 to chassis", SLATE),
     ("diffuser", "Diffuser + 24 LEDs", "45° downlight", GOLD), ("chassis", "Mid-chassis", "static lower body", SLATE),
     ("hx711", "HX711 ADC", "24-bit", SLATE), ("base", "Baseplate", "LiPo · electronics", SLATE)]
svg = [f'<image href="CAD_section_loadcell.png" x="{X0}" y="{Y0}" width="{W_IMG}" height="{H_IMG}"/>']
def col(items, side):
    items = sorted(items, key=lambda t: A[t[0]][1])
    n = len(items); top, bot = 150, 1560
    for i, (key, t, sub, c) in enumerate(items):
        px, py = X0 + A[key][0] * k, Y0 + A[key][1] * k
        ty = top + i * (bot - top) / max(n - 1, 1)
        if side == "L":
            tx, anchor, lx = 640, "end", 670
            ex = X0 - 30
        else:
            tx, anchor, lx = W - 640, "start", W - 670
            ex = X0 + W_IMG + 30
        svg.append(f'<polyline points="{lx},{ty - 10} {ex},{ty - 10} {px},{py}" fill="none" stroke="{c}" stroke-width="3"/>')
        svg.append(f'<circle cx="{px}" cy="{py}" r="10" fill="#fff" stroke="{c}" stroke-width="5"/>')
        svg.append(f'<text x="{tx}" y="{ty}" text-anchor="{anchor}" font-size="40" font-weight="700" fill="{c}">{t}</text>')
        svg.append(f'<text x="{tx}" y="{ty + 42}" text-anchor="{anchor}" font-size="31" font-weight="500" fill="{MUTED}">{sub}</text>')
col(L, "L"); col(R, "R")
html = f'''<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@500;700&display=swap" rel="stylesheet">
<style>html,body{{margin:0;background:#fff}} text{{font-family:'Plus Jakarta Sans','Segoe UI',sans-serif}}</style></head>
<body><svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{"".join(svg)}</svg></body></html>'''
(out / "section_annotated.html").write_text(html, encoding="utf-8")
print(W, H)
