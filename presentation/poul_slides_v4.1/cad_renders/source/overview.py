"""Assembly overview (iso + labelled exploded) and a combined section + iso image."""
import json, pathlib
from PIL import Image
O = pathlib.Path("out"); O2 = pathlib.Path("out2")
FONT = "'Plus Jakarta Sans','Segoe UI',Arial,sans-serif"
INK, MUTED = "#141A26", "#6B7280"
def t(x, y, s, size, fill, w=600, a="start"):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{w}" fill="{fill}" text-anchor="{a}">{s}</text>'
def page(body, W, H):
    return f"""<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@500;600;700;800&display=swap" rel="stylesheet">
<style>html,body{{margin:0;background:#fff}} svg{{display:block}} text{{font-family:{FONT}}}</style></head>
<body><svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{body}</svg></body></html>"""

# ---------- overview ----------
W, H = 3200, 1800
b = []
hero = Image.open(O / "CAD_hero_iso.png"); hh = 1480; hw = hero.width * hh / hero.height
hx, hy = 200, 210
b.append(t(hx, 120, "ASSEMBLY", 34, "#1F7FD1", 800))
b.append(t(hx, 168, "Ø86 mm · 78.5 mm tall · tumbler clamps on top", 30, MUTED, 500))
b.append(f'<image href="../out/CAD_hero_iso.png" x="{hx}" y="{hy}" width="{hw:.0f}" height="{hh}"/>')
ex = Image.open(O / "CAD_exploded.png"); A = json.load(open(O / "CAD_exploded.json"))
eh = 1560; k = eh / ex.height; ew = ex.width * k
exx, eyy = 1820, 200
b.append(t(exx, 120, "EXPLODED", 34, "#1F7FD1", 800))
b.append(t(exx, 168, "6 printed parts + COTS", 30, MUTED, 500))
b.append(f'<image href="../out/CAD_exploded.png" x="{exx}" y="{eyy}" width="{ew:.0f}" height="{eh}"/>')
L = {"ClampCollar": ("Clamp collar", "ASA", "#2A5486"), "TPU_Liner": ("Grip liner", "TPU", "#8C96A3"),
     "Part1_Cradle": ("Cradle + 12-finger collet", "ASA", "#1F7FD1"), "LoadCell": ("1 kg load cell", "COTS", "#7F8A99"),
     "Part4_MidChassis": ("Mid-chassis", "PLA", "#5E6B7E"), "DiffuserRing": ("Diffuser ring", "PLA", "#C49A00"),
     "WS2812B": ("24-LED ring", "COTS", "#7F8A99"), "Part5_Baseplate": ("Baseplate + electronics", "PLA", "#3B4555"),
     "Qi_Receiver": ("Qi RX coil", "COTS", "#B8682E")}
lx = exx + ew + 90
for key, (name, chip, col) in L.items():
    y = eyy + A[key][1] * k
    b.append(f'<line x1="{exx + ew * 0.86:.0f}" y1="{y:.0f}" x2="{lx - 18}" y2="{y:.0f}" stroke="#C3CBD6" stroke-width="3"/>')
    b.append(f'<circle cx="{exx + ew * 0.86:.0f}" cy="{y:.0f}" r="6" fill="#C3CBD6"/>')
    b.append(f'<rect x="{lx}" y="{y - 22:.0f}" width="96" height="40" rx="20" fill="{col}"/>')
    b.append(t(lx + 48, y + 9, chip, 22, "#fff", 800, "middle"))
    b.append(t(lx + 116, y + 12, name, 34, INK, 700))
(O2 / "overview.html").write_text(page("".join(b), W, H), encoding="utf-8")

# ---------- combined: clean section + iso ----------
sec = Image.open(O2 / "section2d_clean.png").crop((820, 100, 2380, 1680)); sec.save(O2 / "_sec_crop.png")
b = []
b.append(t(120, 110, "SECTION A–A", 34, "#1F7FD1", 800))
b.append(t(120, 156, "through the load-cell axis", 30, MUTED, 500))
b.append(f'<image href="_sec_crop.png" x="80" y="190" width="{sec.width}" height="{sec.height}"/>')
hh = 1250; hw = hero.width * hh / hero.height
b.append(t(1960, 110, "ASSEMBLY", 34, "#1F7FD1", 800))
b.append(t(1960, 156, "CAD v4.1 · Ø86 mm", 30, MUTED, 500))
b.append(f'<image href="../out/CAD_hero_iso.png" x="1960" y="260" width="{hw:.0f}" height="{hh}"/>')
items = [("#1F7FD1", "Floating upper body"), ("#7B889C", "Static lower body"), ("#D9DEE5", "Load cell"), ("#2E8A55", "Electronics")]
y = 1660; x = 1960
for i, (c, lab) in enumerate(items):
    xx = x + (i % 2) * 560; yy = y + (i // 2) * 60 - 60
    b.append(f'<rect x="{xx}" y="{yy - 28}" width="34" height="34" rx="7" fill="{c}" stroke="#00000022"/>')
    b.append(t(xx + 50, yy, lab, 30, INK, 600))
(O2 / "combined.html").write_text(page("".join(b), W, H), encoding="utf-8")
print("ok")
