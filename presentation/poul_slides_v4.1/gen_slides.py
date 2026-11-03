"""Generate three SmartBottle slide illustrations (v4.1 values) as HTML/SVG pages.

Values come from docs/PROJECT_STATE.md and mechanical/custom_parts_dfm.md (CAD v4.1).
Rendered to PNG afterwards with headless Edge.
"""
import math
import pathlib
import sys

OUT = pathlib.Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)

# Palette matched to the slide deck (blue accent, slate secondary)
BLUE = "#1F7FD1"
BLUE_D = "#155E9E"
BLUE_L = "#DCEBFA"
NAVY = "#1E3550"
SLATE = "#5E6B7E"
SLATE_D = "#3B4555"
SLATE_L = "#E6E9EE"
INK = "#141A26"
MUTED = "#6B7280"
AMBER = "#E39A2D"
ALU = "#B9C1CC"
RED = "#D64545"
GREEN = "#2E9E6B"
GLOW = "#FFE7A8"
BG = "#FFFFFF"

FONT = "'Plus Jakarta Sans','Segoe UI',Arial,sans-serif"


def page(svg, w, h):
    return f"""<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;700;800&display=swap" rel="stylesheet">
<style>html,body{{margin:0;padding:0;background:{BG};}} svg{{display:block}}
text{{font-family:{FONT};}}</style></head><body>
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
{DEFS}
{svg}
</svg></body></html>"""


DEFS = f"""<defs>
<marker id="arA" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
  <path d="M0,0 L10,5 L0,10 z" fill="{AMBER}"/></marker>
<marker id="arB" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
  <path d="M0,0 L10,5 L0,10 z" fill="{BLUE}"/></marker>
<marker id="arS" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
  <path d="M0,0 L10,5 L0,10 z" fill="{SLATE_D}"/></marker>
<marker id="arR" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
  <path d="M0,0 L10,5 L0,10 z" fill="{RED}"/></marker>
<marker id="arG" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
  <path d="M0,0 L10,5 L0,10 z" fill="#E0A100"/></marker>
<pattern id="hatchB" width="10" height="10" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
  <rect width="10" height="10" fill="{BLUE}"/><line x1="0" y1="0" x2="0" y2="10" stroke="{BLUE_D}" stroke-width="3"/></pattern>
<pattern id="hatchS" width="10" height="10" patternUnits="userSpaceOnUse" patternTransform="rotate(-45)">
  <rect width="10" height="10" fill="{SLATE}"/><line x1="0" y1="0" x2="0" y2="10" stroke="{SLATE_D}" stroke-width="3"/></pattern>
<pattern id="hatchN" width="10" height="10" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
  <rect width="10" height="10" fill="{NAVY}"/><line x1="0" y1="0" x2="0" y2="10" stroke="#10213A" stroke-width="3"/></pattern>
<linearGradient id="water" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0" stop-color="#BFE0FA" stop-opacity="0.55"/><stop offset="1" stop-color="#7FBFEF" stop-opacity="0.75"/></linearGradient>
<linearGradient id="fadeTop" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0" stop-color="#fff" stop-opacity="1"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<radialGradient id="halo" cx="0.5" cy="0.5" r="0.5">
  <stop offset="0.55" stop-color="{GLOW}" stop-opacity="0"/><stop offset="0.75" stop-color="#FFD36B" stop-opacity="0.85"/>
  <stop offset="1" stop-color="#FFD36B" stop-opacity="0"/></radialGradient>
<radialGradient id="haloSoft" cx="0.5" cy="0.5" r="0.5">
  <stop offset="0" stop-color="#FFD36B" stop-opacity="0.9"/><stop offset="1" stop-color="#FFD36B" stop-opacity="0"/></radialGradient>
<filter id="shadow" x="-20%" y="-20%" width="140%" height="140%">
  <feDropShadow dx="0" dy="6" stdDeviation="8" flood-color="#0B1B33" flood-opacity="0.18"/></filter>
<filter id="blur8"><feGaussianBlur stdDeviation="8"/></filter>
<filter id="blur3"><feGaussianBlur stdDeviation="3"/></filter>
</defs>"""


def text(x, y, s, size=22, fill=INK, weight=500, anchor="start", italic=False):
    st = ' font-style="italic"' if italic else ""
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" '
            f'text-anchor="{anchor}"{st}>{s}</text>')


def callout(tx, ty, px, py, title, sub, color, anchor="start", elbow_x=None):
    """Label at (tx,ty) with a leader to point (px,py)."""
    out = []
    ly = ty + 40
    x_end = tx + 330 if anchor == "start" else tx - 330
    out.append(f'<polyline points="{tx},{ly} {x_end},{ly} {px},{py}" '
               f'fill="none" stroke="{color}" stroke-width="2" stroke-linejoin="round"/>')
    out.append(f'<circle cx="{px}" cy="{py}" r="5" fill="{BG}" stroke="{color}" stroke-width="3"/>')
    out.append(text(tx, ty, title, 23, color, 700, anchor))
    if sub:
        out.append(text(tx, ty + 27, sub, 19, MUTED, 500, anchor))
    return "\n".join(out)


# ---------------------------------------------------------------------------
# Image 1 — decoupled architecture, schematic section
# ---------------------------------------------------------------------------
def image1():
    W, H = 1800, 880
    s = []
    desk = 770
    # desk
    s.append(f'<rect x="300" y="{desk}" width="1200" height="14" rx="3" fill="#D8C7A8"/>')
    s.append(f'<rect x="300" y="{desk + 14}" width="1200" height="6" fill="#C2AE8B"/>')

    # light halo on desk (from diffuser)
    s.append(f'<ellipse cx="900" cy="{desk + 2}" rx="420" ry="16" fill="url(#haloSoft)" opacity="0.55" filter="url(#blur3)"/>')

    # ---------- tumbler ----------
    s.append(f'<rect x="646" y="110" width="508" height="378" rx="10" fill="url(#water)" stroke="#8FB4D3" stroke-width="3"/>')
    s.append(f'<path d="M650,190 Q775,175 900,190 T1150,190" fill="none" stroke="#5FA8E6" stroke-width="3"/>')
    s.append(f'<rect x="640" y="90" width="520" height="90" fill="url(#fadeTop)"/>')
    s.append(text(900, 300, "TUMBLER", 26, "#2C6EA8", 800, "middle"))
    s.append(text(900, 330, "Starbucks · Lock&amp;Lock · …", 20, "#2C6EA8", 500, "middle"))

    # ---------- LOWER BODY (static, slate) ----------
    # baseplate (Part 5)
    s.append(f'<rect x="600" y="660" width="600" height="{desk - 660}" rx="6" fill="url(#hatchS)" stroke="{SLATE_D}" stroke-width="2"/>')
    # pockets in baseplate
    s.append(f'<rect x="635" y="672" width="210" height="58" rx="5" fill="{SLATE_L}" stroke="{SLATE_D}" stroke-width="2"/>')
    s.append(text(790, 708, "LiPo", 19, SLATE_D, 700, "middle"))
    s.append(f'<rect x="862" y="682" width="160" height="40" rx="5" fill="#CFE8DA" stroke="{SLATE_D}" stroke-width="2"/>')
    s.append(text(942, 708, "HX711", 18, SLATE_D, 700, "middle"))
    s.append(f'<rect x="1040" y="676" width="130" height="50" rx="5" fill="{SLATE_L}" stroke="{SLATE_D}" stroke-width="2"/>')
    s.append(text(1105, 707, "TP4056", 18, SLATE_D, 700, "middle"))
    # Qi coil recess on underside
    s.append(f'<rect x="735" y="{desk - 12}" width="330" height="12" fill="#C8763A" stroke="#8A4A1E" stroke-width="1.5"/>')
    for i in range(10):
        x = 745 + i * 32
        s.append(f'<line x1="{x}" y1="{desk - 11}" x2="{x}" y2="{desk - 1}" stroke="#8A4A1E" stroke-width="1.5"/>')

    # diffuser ring (between chassis and base), glowing
    for x0 in (582, 1188):
        s.append(f'<rect x="{x0}" y="642" width="30" height="18" rx="3" fill="#FFF6DA" stroke="#E0B54A" stroke-width="2"/>')
    s.append(f'<rect x="590" y="645" width="14" height="12" rx="2" fill="#FFC93C" filter="url(#blur3)"/>')
    s.append(f'<rect x="1196" y="645" width="14" height="12" rx="2" fill="#FFC93C" filter="url(#blur3)"/>')
    # 45° light rays down onto desk
    for x0, d in ((586, -1), (1214, 1)):
        for k in range(3):
            xs = x0 + d * k * 2
            ys = 656 + k * 2
            L = 90 + k * 12
            s.append(f'<line x1="{xs}" y1="{ys}" x2="{xs + d * L}" y2="{ys + L}" stroke="#F2B630" '
                     f'stroke-width="3" stroke-dasharray="8 7" opacity="{0.9 - k * 0.25}"/>')

    # mid-chassis (Part 4): walls + floor
    s.append(f'<path d="M605,532 h20 v108 h550 v-108 h20 v128 h-590 z" fill="url(#hatchS)" stroke="{SLATE_D}" stroke-width="2"/>')
    # pedestal fixed end
    s.append(f'<rect x="665" y="597" width="80" height="43" fill="url(#hatchS)" stroke="{SLATE_D}" stroke-width="2"/>')
    # overload stop
    s.append(f'<rect x="1045" y="612" width="80" height="28" fill="url(#hatchS)" stroke="{SLATE_D}" stroke-width="2"/>')
    # ESP32 + IMU on chassis floor
    s.append(f'<rect x="800" y="612" width="110" height="28" rx="4" fill="#2F3B4C" stroke="{INK}" stroke-width="1.5"/>')
    s.append(text(855, 632, "ESP32-C3", 15, "#FFFFFF", 700, "middle"))
    s.append(f'<rect x="925" y="618" width="70" height="22" rx="4" fill="#3B6E9E" stroke="{INK}" stroke-width="1.5"/>')
    s.append(text(960, 634, "IMU", 15, "#FFFFFF", 700, "middle"))

    # ---------- load cell ----------
    s.append(f'<rect x="680" y="557" width="450" height="38" rx="4" fill="{ALU}" stroke="{SLATE_D}" stroke-width="2"/>')
    # flexure holes (binocular)
    s.append(f'<path d="M850,568 h100 a8,8 0 0 1 0,16 h-100 a8,8 0 0 1 0,-16 z" fill="#F4F6F8" stroke="{SLATE_D}" stroke-width="1.5"/>')
    s.append(f'<rect x="880" y="557" width="40" height="7" fill="#F5D46A" stroke="#B8901E" stroke-width="1"/>')
    # fixed-end M5 bolt (down into pedestal)
    s.append(f'<rect x="697" y="548" width="16" height="70" fill="#8E97A3" stroke="{INK}" stroke-width="1.5"/>')
    s.append(f'<rect x="690" y="545" width="30" height="9" rx="2" fill="#6E7784" stroke="{INK}" stroke-width="1.5"/>')
    # overload gap dimension (exaggerated)
    s.append(f'<line x1="1140" y1="595" x2="1160" y2="595" stroke="{RED}" stroke-width="2"/>')
    s.append(f'<line x1="1140" y1="612" x2="1160" y2="612" stroke="{RED}" stroke-width="2"/>')

    # ---------- UPPER BODY (floating, blue) ----------
    # cradle floor
    s.append(f'<rect x="560" y="490" width="680" height="28" fill="url(#hatchB)" stroke="{BLUE_D}" stroke-width="2"/>')
    # skirt with drip lip (overlaps chassis wall, gap ~1 mm)
    s.append(f'<path d="M560,518 h18 v80 l-9,14 l-9,-14 z" fill="url(#hatchB)" stroke="{BLUE_D}" stroke-width="2"/>')
    s.append(f'<path d="M1222,518 h18 v80 l-9,14 l-9,-14 z" fill="url(#hatchB)" stroke="{BLUE_D}" stroke-width="2"/>')
    # live-end boss + M4 bolts down to cell
    s.append(f'<rect x="1055" y="518" width="60" height="39" fill="url(#hatchB)" stroke="{BLUE_D}" stroke-width="2"/>')
    s.append(f'<rect x="1068" y="500" width="12" height="80" fill="#8E97A3" stroke="{INK}" stroke-width="1.2"/>')
    s.append(f'<rect x="1090" y="500" width="12" height="80" fill="#8E97A3" stroke="{INK}" stroke-width="1.2"/>')
    # collet fingers (cradle walls) + TPU liner
    s.append(f'<rect x="622" y="215" width="18" height="275" fill="url(#hatchB)" stroke="{BLUE_D}" stroke-width="2"/>')
    s.append(f'<rect x="1160" y="215" width="18" height="275" fill="url(#hatchB)" stroke="{BLUE_D}" stroke-width="2"/>')
    s.append(f'<rect x="640" y="300" width="6" height="190" fill="#9AA5B4"/>')
    s.append(f'<rect x="1154" y="300" width="6" height="190" fill="#9AA5B4"/>')
    # finger slits
    for y in (230, 260):
        pass
    # clamp collar with thread teeth
    for side in (-1, 1):
        x_in = 622 if side < 0 else 1178
        x_out = x_in - 34 if side < 0 else x_in + 34
        xa, xb = (x_out, x_in) if side < 0 else (x_in, x_out)
        s.append(f'<polygon points="{xa},{280} {xb},{280} {xb},{410} {xa},{410}" fill="url(#hatchN)" stroke="#10213A" stroke-width="2"/>')
        # cone contact hint
        tx = x_in
        teeth = " ".join(f"{tx},{400 + k * 14} {tx + side * -7},{407 + k * 14}" for k in range(5))
        s.append(f'<polyline points="{tx},{400} {teeth}" fill="none" stroke="#10213A" stroke-width="2"/>')
        # rotation hint

    # drip droplets falling outside
    for (x, y, r) in ((569, 640, 6), (569, 672, 5), (569, 702, 4)):
        s.append(f'<path d="M{x},{y - r * 1.8} Q{x + r},{y} {x},{y + r} Q{x - r},{y} {x},{y - r * 1.8} z" fill="#5FA8E6"/>')

    # ---------- load path (amber) ----------
    s.append(f'<polyline points="1085,380 1085,520 1085,576 760,576 705,600 705,{desk - 20}" fill="none" '
             f'stroke="{AMBER}" stroke-width="6" stroke-dasharray="14 9" stroke-linejoin="round" marker-end="url(#arA)" opacity="0.95"/>')
    s.append(f'<circle cx="1085" cy="380" r="9" fill="{AMBER}"/>')
    s.append(text(1100, 372, "m·g", 22, AMBER, 800))

    # ---------- "zero wires cross" badge on the air gap ----------
    s.append(f'<g filter="url(#shadow)"><rect x="760" y="454" width="280" height="30" rx="15" fill="{BG}" stroke="{GREEN}" stroke-width="2.5"/></g>')
    s.append(text(900, 476, "✓  0 wires cross the gap", 19, GREEN, 800, "middle"))

    # ---------- callouts: upper body (left, blue) ----------
    L = 70
    s.append(text(L - 14, 120, "UPPER BODY", 30, BLUE, 800))
    s.append(text(L - 14, 150, "floating cradle — 100 % passive", 20, MUTED, 500))
    s.append(callout(L, 230, 590, 300, "Clamp collar + collet", "12 fingers · 20° cone · P3 thread", BLUE))
    s.append(callout(L, 330, 643, 360, "TPU liner", "grips the tumbler wall", BLUE))
    s.append(callout(L, 430, 600, 504, "Cradle (ASA)", "carries the drink", BLUE))
    s.append(callout(L, 530, 569, 586, "Overlapping drip lip", "condensate drips outside", BLUE))
    # left, slate
    s.append(callout(L, 640, 705, 610, "Fixed end · M5", "bolted to chassis pedestal", SLATE_D))

    # ---------- callouts: lower body (right, slate) ----------
    R = 1745
    s.append(text(R + 14, 120, "LOWER BODY", 30, SLATE_D, 800, "end"))
    s.append(text(R + 14, 150, "static desk enclosure", 20, MUTED, 500, "end"))
    s.append(callout(R, 230, 1096, 520, "Live end · 2 × M4", "the ONLY contact to the cradle", BLUE, "end"))
    s.append(callout(R, 330, 905, 576, "1 kg load cell", "VLT-LCS002 + HX711 24-bit ADC", AMBER, "end"))
    s.append(callout(R, 430, 1150, 604, "0.35 mm overload stop", "beam bottoms out → desk", RED, "end"))
    s.append(callout(R, 530, 1200, 651, "Diffuser + 24-LED ring", "45° downlight halo", "#C48A00", "end"))
    s.append(callout(R, 640, 1185, 700, "Baseplate (PLA)", "LiPo · TP4056 · HX711 · Qi RX", SLATE_D, "end"))

    # ---------- legend ----------
    ly = 838
    items = [(BLUE, "Upper body (floating)"), (SLATE, "Lower body (static)"), (AMBER, "Load path"), (ALU, "Load cell")]
    x = 380
    for c, lab in items:
        s.append(f'<rect x="{x}" y="{ly - 16}" width="22" height="22" rx="4" fill="{c}"/>')
        s.append(text(x + 32, ly + 1, lab, 19, INK, 600))
        x += 270
    s.append(text(1745, ly + 1, "Schematic section · not to scale", 17, MUTED, 500, "end", True))
    return page("\n".join(s), W, H), W, H


# ---------------------------------------------------------------------------
# Image 2 — three innovation panels (each 900 × 620)
# ---------------------------------------------------------------------------
PW, PH = 900, 620


def panel_collet():
    s = []
    cx = 450
    # tumbler
    s.append(f'<rect x="{cx - 150}" y="40" width="300" height="470" rx="10" fill="url(#water)" stroke="#8FB4D3" stroke-width="3"/>')
    s.append(f'<rect x="{cx - 160}" y="30" width="320" height="80" fill="url(#fadeTop)"/>')
    s.append(text(cx, 300, "Ø 69.6 – 74 mm", 30, "#2C6EA8", 800, "middle"))
    s.append(text(cx, 334, "tumbler range", 20, "#2C6EA8", 500, "middle"))
    for side in (-1, 1):
        xi = cx + side * 150           # tumbler wall
        # TPU liner
        s.append(f'<rect x="{min(xi, xi + side * 7)}" y="230" width="7" height="280" fill="#9AA5B4"/>')
        xf = xi + side * 7             # finger inner face
        # finger (tilted inward at the tip when clamped)
        tip_in = xf
        pts = [(xf + side * 2, 510), (xf + side * 22, 510), (xf + side * 22, 360), (tip_in + side * 20, 160), (tip_in, 160), (xf, 360)]
        s.append('<polygon points="' + " ".join(f"{x},{y}" for x, y in pts) + f'" fill="url(#hatchB)" stroke="{BLUE_D}" stroke-width="2"/>')
        # cradle body below
        # collar with 20° internal cone
        xo = xf + side * 22
        coll = [(xo, 380), (xo + side * 70, 380), (xo + side * 70, 175), (tip_in + side * 22, 175), (xo, 340)]
        s.append('<polygon points="' + " ".join(f"{x},{y}" for x, y in coll) + f'" fill="url(#hatchN)" stroke="#10213A" stroke-width="2"/>')
        # thread teeth below collar
        teeth = []
        for k in range(6):
            y = 392 + k * 18
            teeth += [(xo, y), (xo + side * 9, y + 9)]
        s.append('<polyline points="' + " ".join(f"{x},{y}" for x, y in teeth) + f'" fill="none" stroke="#10213A" stroke-width="2.5"/>')
        # squeeze arrows
        s.append(f'<line x1="{xo + side * 120}" y1="220" x2="{tip_in + side * 30}" y2="220" stroke="{BLUE}" stroke-width="5" marker-end="url(#arB)"/>')
    s.append(f'<rect x="{cx - 250}" y="510" width="500" height="34" fill="url(#hatchB)" stroke="{BLUE_D}" stroke-width="2"/>')
    # rotation arrow around collar
    s.append(f'<path d="M{cx - 230},128 A230,38 0 0 0 {cx + 230},128" fill="none" stroke="{BLUE}" stroke-width="5" '
             f'stroke-dasharray="0" marker-end="url(#arB)" transform="translate(0,0)"/>')
    s.append(text(cx, 100, "↻ twist collar", 26, BLUE, 800, "middle"))
    # labels
    s.append(text(40, 590, "20° cone pushes 12 fingers inward · TPU liner adds friction", 21, MUTED, 600))
    return "\n".join(s)


def panel_overload():
    s = []
    y0 = 250
    # chassis base
    s.append(f'<rect x="60" y="430" width="780" height="40" fill="url(#hatchS)" stroke="{SLATE_D}" stroke-width="2"/>')
    s.append(f'<rect x="60" y="{y0 + 50}" width="150" height="130" fill="url(#hatchS)" stroke="{SLATE_D}" stroke-width="2"/>')
    s.append(text(135, 410, "fixed end", 18, "#FFFFFF", 700, "middle"))
    # overload stop
    s.append(f'<rect x="650" y="{y0 + 92}" width="140" height="88" fill="url(#hatchS)" stroke="{SLATE_D}" stroke-width="2"/>')
    s.append(text(720, y0 + 150, "STOP", 22, "#FFFFFF", 800, "middle"))
    # undeflected beam (ghost)
    s.append(f'<rect x="80" y="{y0}" width="720" height="50" rx="5" fill="{ALU}" stroke="{SLATE_D}" stroke-width="2.5"/>')
    s.append(f'<path d="M330,{y0 + 15} h220 a10,10 0 0 1 0,20 h-220 a10,10 0 0 1 0,-20 z" fill="#F4F6F8" stroke="{SLATE_D}" stroke-width="2"/>')
    s.append(f'<rect x="410" y="{y0}" width="60" height="9" fill="#F5D46A" stroke="#B8901E"/>')
    s.append(f'<rect x="110" y="{y0 - 14}" width="34" height="12" rx="2" fill="#6E7784"/>')
    # deflected beam outline (dashed red, touching stop)
    s.append(f'<path d="M210,{y0 + 50} Q520,{y0 + 52} 800,{y0 + 92}" fill="none" stroke="{RED}" stroke-width="3" stroke-dasharray="10 8"/>')
    s.append(f'<path d="M210,{y0} Q520,{y0 + 2} 800,{y0 + 42}" fill="none" stroke="{RED}" stroke-width="3" stroke-dasharray="10 8"/>')
    # gap dimension
    gx = 830
    s.append(f'<line x1="800" y1="{y0 + 50}" x2="{gx + 12}" y2="{y0 + 50}" stroke="{INK}" stroke-width="1.5"/>')
    s.append(f'<line x1="790" y1="{y0 + 92}" x2="{gx + 12}" y2="{y0 + 92}" stroke="{INK}" stroke-width="1.5"/>')
    s.append(f'<line x1="{gx}" y1="{y0 + 54}" x2="{gx}" y2="{y0 + 88}" stroke="{INK}" stroke-width="2" marker-start="url(#arS)" marker-end="url(#arS)"/>')
    s.append(text(895, y0 + 135, "0.35 mm", 24, RED, 800, "end"))
    # force arrow (lid press)
    s.append(f'<line x1="740" y1="70" x2="740" y2="{y0 - 10}" stroke="{RED}" stroke-width="9" marker-end="url(#arR)"/>')
    s.append(text(700, 100, "hard lid press", 22, RED, 800, "end"))
    s.append(text(700, 128, "F above rated 1 kg", 19, MUTED, 600, "end"))
    # shunt path
    s.append(f'<polyline points="720,{y0 + 180} 720,450 720,520" fill="none" stroke="{AMBER}" stroke-width="7" stroke-dasharray="14 9" marker-end="url(#arA)"/>')
    s.append(f'<rect x="40" y="520" width="820" height="12" rx="3" fill="#D8C7A8"/>')
    s.append(text(700, 506, "force → desk", 20, AMBER, 800, "end"))
    s.append(text(40, 590, "Beam bottoms out on the stop before it can overstrain", 21, MUTED, 600))
    return "\n".join(s)


def ell(cx, cy, rx, ry, **kw):
    a = " ".join(f'{k.replace("_", "-")}="{v}"' for k, v in kw.items())
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" {a}/>'


def panel_halo():
    s = []
    cx = 450
    desk_y = 430
    # desk
    s.append(f'<rect x="0" y="{desk_y - 40}" width="{PW}" height="230" fill="#EFE6D6"/>')
    # halo on desk
    s.append(ell(cx, desk_y + 30, 400, 110, fill="url(#halo)", filter="url(#blur8)"))
    s.append(ell(cx, desk_y + 30, 330, 85, fill="none", stroke="#FFD36B", stroke_width="10", opacity="0.6", filter="url(#blur8)"))
    # base cylinder (perspective)
    rx, ry = 200, 46
    top, bot = 250, 395
    s.append(f'<path d="M{cx - rx},{top} V{bot} A{rx},{ry} 0 0 0 {cx + rx},{bot} V{top} z" fill="{SLATE}"/>')
    s.append(f'<path d="M{cx - rx},{top} V{bot} A{rx},{ry} 0 0 0 {cx - 60},{bot + ry - 3} V{top + ry - 3} A{rx},{ry} 0 0 1 {cx - rx},{top} z" fill="{SLATE_D}" opacity="0.35"/>')
    # glowing diffuser band
    band = 352
    s.append(f'<path d="M{cx - rx - 6},{band} V{band + 18} A{rx + 6},{ry + 2} 0 0 0 {cx + rx + 6},{band + 18} V{band} A{rx + 6},{ry + 2} 0 0 1 {cx - rx - 6},{band} z" fill="#FFF3C9" stroke="#E8B53A" stroke-width="2"/>')
    s.append(f'<path d="M{cx - rx},{band + 22} A{rx + 6},{ry + 2} 0 0 0 {cx + rx},{band + 22}" fill="none" stroke="#FFC93C" stroke-width="10" opacity="0.8" filter="url(#blur3)"/>')
    # upper body (cradle) above
    s.append(f'<path d="M{cx - rx},{top - 120} V{top} A{rx},{ry} 0 0 0 {cx + rx},{top} V{top - 120} z" fill="{BLUE}"/>')
    s.append(ell(cx, top - 120, rx, ry, fill=BLUE_L, stroke=BLUE_D, stroke_width="2"))
    s.append(ell(cx, top - 120, rx - 30, ry - 7, fill="#BFD8F2"))
    # 45° rays downward from band
    for x0, d in ((cx - rx - 4, -1), (cx + rx + 4, 1)):
        for k in range(3):
            xs, ys = x0, band + 14 + k * 9
            L = 70 + k * 10
            s.append(f'<line x1="{xs}" y1="{ys}" x2="{xs + d * L}" y2="{ys + L}" stroke="#F2B630" stroke-width="4" '
                     f'stroke-linecap="round" marker-end="url(#arG)" opacity="{1 - k * 0.2}"/>')
    # 45° marker
    s.append(f'<path d="M{cx + rx + 4},{band + 80} h60" stroke="{INK}" stroke-width="1.5" stroke-dasharray="5 4"/>')
    s.append(text(cx + rx + 72, band + 72, "45°", 22, INK, 800))
    # eye — no glare
    ex, ey = 70, 52
    s.append(f'<path d="M{ex - 34},{ey} Q{ex},{ey - 24} {ex + 34},{ey} Q{ex},{ey + 24} {ex - 34},{ey} z" fill="#fff" stroke="{INK}" stroke-width="2.5"/>')
    s.append(f'<circle cx="{ex}" cy="{ey}" r="9" fill="{INK}"/>')
    s.append(f'<line x1="{ex - 40}" y1="{ey + 30}" x2="{ex + 40}" y2="{ey - 30}" stroke="{GREEN}" stroke-width="0"/>')
    s.append(text(ex + 50, ey - 4, "no glare", 22, GREEN, 800))
    s.append(text(ex + 50, ey + 22, "light aims at the desk", 19, MUTED, 600))
    s.append(text(40, 590, "24 × WS2812B under a PLA diffuser with a 45° prism edge", 21, MUTED, 600))
    return "\n".join(s)


def image2():
    panels = [panel_collet(), panel_overload(), panel_halo()]
    names = ["collet", "overload", "halo"]
    pages = []
    for name, p in zip(names, panels):
        pages.append((name, page(p, PW, PH), PW, PH))
    # combined strip
    gap = 60
    W = PW * 3 + gap * 2
    s = []
    for i, p in enumerate(panels):
        s.append(f'<g transform="translate({i * (PW + gap)},0)">{p}</g>')
    pages.append(("strip", page("\n".join(s), W, PH), W, PH))
    return pages


# ---------------------------------------------------------------------------
# Image 3 — exploded part stack + fabrication facts
# ---------------------------------------------------------------------------
def shade(base_hex, f):
    h = base_hex.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    if f < 1:
        r, g, b = (int(c * f) for c in (r, g, b))
    else:
        r, g, b = (int(c + (255 - c) * (f - 1)) for c in (r, g, b))
    return f"#{r:02X}{g:02X}{b:02X}"


def cylinder(cx, ytop, rx, h, color, ring_inner=None, opacity=1.0, extras=""):
    ry = rx * 0.26
    gid = f"g{abs(hash((cx, ytop, color))) % 10**8}"
    g = (f'<linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="0">'
         f'<stop offset="0" stop-color="{shade(color, 0.62)}"/><stop offset="0.38" stop-color="{shade(color, 1.18)}"/>'
         f'<stop offset="1" stop-color="{shade(color, 0.55)}"/></linearGradient>')
    out = [f'<defs>{g}</defs><g opacity="{opacity}">']
    out.append(f'<path d="M{cx - rx},{ytop} V{ytop + h} A{rx},{ry} 0 0 0 {cx + rx},{ytop + h} V{ytop} z" fill="url(#{gid})" stroke="{shade(color, 0.5)}" stroke-width="1.5"/>')
    out.append(ell(cx, ytop, rx, ry, fill=shade(color, 1.25), stroke=shade(color, 0.5), stroke_width="1.5"))
    if ring_inner:
        out.append(ell(cx, ytop + 2, ring_inner, ring_inner * 0.26, fill=shade(color, 0.45)))
    out.append(extras)
    out.append("</g>")
    return "\n".join(out)


def image3():
    W, H = 1800, 1080
    s = []
    cx = 1000
    rx = 230
    # assembly axis
    s.append(f'<line x1="{cx}" y1="40" x2="{cx}" y2="930" stroke="#B8C2CF" stroke-width="2" stroke-dasharray="10 8"/>')

    parts = []  # (ytop, h, label, sub, material_chip, chip_color)
    y = 90
    # 1 clamp collar
    knurl = "".join(
        f'<line x1="{cx + rx * math.sin(a):.1f}" y1="{y + 8 + rx * 0.26 * math.cos(a):.1f}" '
        f'x2="{cx + rx * math.sin(a):.1f}" y2="{y + 52 + rx * 0.26 * math.cos(a):.1f}" stroke="#0E1D30" stroke-width="2"/>'
        for a in [math.radians(t) for t in range(-80, 81, 16)])
    s.append(cylinder(cx, y, rx, 60, NAVY, ring_inner=rx - 22, extras=knurl))
    parts.append((y, 60, "Clamp collar", "P3 RH thread · knurled grip", "ASA", NAVY))
    y += 140
    # 2 TPU liner
    s.append(cylinder(cx, y, rx - 26, 44, "#AEB7C2", ring_inner=rx - 32, opacity=0.95))
    parts.append((y, 44, "Grip liner", "1 mm compliant wall", "TPU", "#8C96A3"))
    y += 120
    # 3 cradle + fingers
    slits = "".join(
        f'<line x1="{cx + (rx - 8) * math.sin(a):.1f}" y1="{y + 4 + (rx - 8) * 0.26 * math.cos(a):.1f}" '
        f'x2="{cx + (rx - 8) * math.sin(a):.1f}" y2="{y + 70 + (rx - 8) * 0.26 * math.cos(a):.1f}" stroke="{BLUE_D}" stroke-width="3"/>'
        for a in [math.radians(t) for t in range(-75, 76, 30)])
    s.append(cylinder(cx, y, rx, 120, BLUE, ring_inner=rx - 20, extras=slits))
    parts.append((y, 120, "Cradle + 12-finger collet", "drip bevel · support-free 45° chamfers", "ASA", BLUE))
    y += 200
    # 4 load cell (bar)
    s.append(f'<g><rect x="{cx - 170}" y="{y}" width="340" height="34" rx="4" fill="{ALU}" stroke="{SLATE_D}" stroke-width="2"/>'
             f'<path d="M{cx - 60},{y + 10} h120 a7,7 0 0 1 0,14 h-120 a7,7 0 0 1 0,-14 z" fill="#F4F6F8" stroke="{SLATE_D}" stroke-width="1.5"/>'
             f'<rect x="{cx - 20}" y="{y}" width="40" height="6" fill="#F5D46A"/>'
             f'<rect x="{cx + 130}" y="{y - 40}" width="10" height="40" fill="#8E97A3"/><rect x="{cx + 150}" y="{y - 40}" width="10" height="40" fill="#8E97A3"/>'
             f'<rect x="{cx - 150}" y="{y + 34}" width="12" height="44" fill="#8E97A3"/></g>')
    parts.append((y, 34, "1 kg load cell", "M5 fixed end · 2 × M4 live end", "COTS", "#7F8A99"))
    y += 110
    # 5 diffuser ring
    s.append(cylinder(cx, y, rx + 2, 14, "#FFF1C2", ring_inner=rx - 30,
                      extras=ell(cx, y + 14, rx + 8, (rx + 8) * 0.26, fill="none", stroke="#FFC93C", stroke_width="8", opacity="0.55", filter="url(#blur3)")))
    parts.append((y, 14, "Diffuser ring", "45° prism edge · 24-LED ring below", "PLA", "#D9A400"))
    y += 80
    # 6 mid-chassis + inserts
    ins = "".join(
        f'<rect x="{cx + dx - 7}" y="{y + dy - 4}" width="14" height="10" rx="2" fill="#D4A437" stroke="#8C6A14"/>'
        for dx, dy in ((-110, 8), (110, 8), (-80, 30), (80, 30)))
    s.append(cylinder(cx, y, rx - 10, 90, "#9AA4B2", ring_inner=rx - 26, extras=ins))
    parts.append((y, 90, "Mid-chassis", "4 × M3 brass inserts · overload stop", "PLA", SLATE))
    y += 160
    # 7 baseplate
    s.append(cylinder(cx, y, rx, 60, SLATE_D, extras=""))
    parts.append((y, 60, "Baseplate", "LiPo · TP4056 · HX711 · Qi recess Ø49", "PLA", SLATE_D))
    y += 110
    # Qi coil
    coil = "".join(ell(cx, y, r, r * 0.26, fill="none", stroke="#B8682E", stroke_width="4") for r in range(30, 95, 12))
    s.append(f'<g>{coil}</g>')
    parts.append((y - 10, 20, "Qi RX coil", "wireless charging from below", "COTS", "#B8682E"))

    # labels on the right
    lx = 1310
    for (yt, h, lab, sub, chip, col) in parts:
        ym = yt + h / 2 + 4
        s.append(f'<line x1="{cx + rx + 20}" y1="{ym}" x2="{lx - 16}" y2="{ym}" stroke="#C3CBD6" stroke-width="2"/>')
        s.append(f'<circle cx="{cx + rx + 20}" cy="{ym}" r="4" fill="#C3CBD6"/>')
        s.append(f'<rect x="{lx}" y="{ym - 26}" width="72" height="28" rx="14" fill="{col}"/>')
        s.append(text(lx + 36, ym - 6, chip, 16, "#FFFFFF", 800, "middle"))
        s.append(text(lx + 86, ym - 5, lab, 23, INK, 700))
        s.append(text(lx + 86, ym + 21, sub, 18, MUTED, 500))

    # fabrication card on the left
    x0, y0, cw, ch = 50, 90, 560, 780
    s.append(f'<g filter="url(#shadow)"><rect x="{x0}" y="{y0}" width="{cw}" height="{ch}" rx="18" fill="#F7F9FC" stroke="#E3E8EF"/></g>')
    s.append(f'<rect x="{x0}" y="{y0}" width="{cw}" height="8" rx="4" fill="{BLUE}"/>')
    s.append(text(x0 + 36, y0 + 60, "FABRICATION", 18, BLUE, 800))
    s.append(text(x0 + 36, y0 + 98, "Parametric CAD → FDM print", 30, INK, 800))
    rows = [
        ("CAD", "SolidWorks, Python-driven, fully parametric"),
        ("✓", "0 interferences in the v4.1 assembly"),
        ("FDM", "Bambu X1E / H2S at SKKU Makerspace"),
        ("Layer", "0.4 nozzle · 0.20 mm layers"),
        ("Infill", "4–5 perimeters · 30–40 % gyroid"),
        ("45°", "Overhangs ≤ 45° → support-free chamfers"),
        ("Wall", "≥ 1.6 mm (4 perimeters)"),
        ("M3", "Brass inserts join chassis + base"),
        ("Gap", "0.35 mm stop · 0.4 mm lift-off stop"),
    ]
    yy = y0 + 170
    for k, v in rows:
        s.append(f'<rect x="{x0 + 36}" y="{yy - 24}" width="74" height="34" rx="8" fill="{BLUE_L}"/>')
        s.append(text(x0 + 73, yy, k, 16, BLUE_D, 800, "middle"))
        s.append(text(x0 + 128, yy, v, 20, INK, 500))
        yy += 64
    return page("\n".join(s), W, H), W, H


if __name__ == "__main__":
    jobs = []
    h1, w, h = image1()
    jobs.append(("Slide1_Decoupled_Architecture", h1, w, h))
    for name, html, w, h in image2():
        jobs.append((f"Slide2_Innovation_{name}", html, w, h))
    h3, w, h = image3()
    jobs.append(("Slide3_Fabrication_Stack", h3, w, h))
    for name, html, w, h in jobs:
        (OUT / f"{name}.html").write_text(html, encoding="utf-8")
        print(f"{name}.html {w} {h}")
