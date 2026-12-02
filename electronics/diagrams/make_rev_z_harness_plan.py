"""Generate rev_z_harness_plan.svg: the rev Z (Tier 0) wiring drawn on the CAD v4.4 plan views.

Two plan views, to scale, seen from above (model X right, model Z down the page, Y towards the viewer):
  left  = Part 5 baseplate top (Y 0-14): battery, TP4056, HX711, tare switch, ring capacitor, LED-ring feed
  right = Part 4 mid-chassis floor (assembly Y 14-16): ESP32-C3, GY-521, load cell, divider resistors
Every wire is drawn. Wires that change level do it at hole A, hole B, hole C or notch D (the IMU hole is unused since
2026-11-26: the IMU wires run on the Part 4 floor under the load cell straight to the ESP32); the same
drop point is used on both plans, so a wire can be followed across.

Sources (geometry and wiring, nothing invented here):
  mechanical/scripts/build_smartbottle_v4_4.py (+ v4 / v4_1 constants), mechanical/v4_design_review.md section 14,
  electronics/schematics.md sections 1, 3.1.0, 3.3-3.7.
Assumed (flagged on the drawing): module pad layouts, SuperMini orientation in its pocket, GY-521 header edge,
battery lead end, ring feed pad position, load-cell cable exit.

Run:  python make_rev_z_harness_plan.py   (writes the SVG next to this file)
"""
import math
import pathlib

OUT = pathlib.Path(__file__).with_name("rev_z_harness_plan.svg")

S = 9.0                         # px per mm
W, H = 1800, 1850
P5 = (520.0, 560.0)             # plan centres, px
P4 = (1340.0, 560.0)
G = 0.40                        # lane spacing inside a drawn bundle, mm

# ---- CAD v4.4 geometry (model X, Z in mm) ------------------------------------------------------------------
R_OUT = 43.0
BATT = (-30.0, 26.0, -11.0, 11.0)
TP_ZONE = [(-9.25, 13.0), (9.25, 13.0), (9.25, 39.5), (8.25, 40.5), (-8.25, 40.5), (-9.25, 39.5)]
NOSE = (-5.0, 5.0, 40.5, 42.75)
WELL = (-15.0, -9.25, 15.0, 21.0)
HX_POCKET = (-18.0, 18.0, -36.0, -13.0)
TROUGH = (-9.0, 26.0, -14.0, -11.0)
CHANNELS = [(-2.0, 2.0, 9.0, 15.0), (-2.0, 2.0, -15.0, -9.0)]
SW_BODY_POCKET = (30.42, 34.42, -6.2, 6.2)
SW_PIN_ZONES = [(27.62, 31.42, 4.75, 7.2), (27.62, 31.42, -7.2, -4.75)]
SW_NOTCHES = [(25.5, 27.82, 5.0, 6.95), (25.5, 27.82, -6.95, -5.0)]
SW_FLANGE = (34.42, 38.02, -6.7, 6.7)
SW_CAPSLOT = (38.02, 42.7, -5.9, 5.9)
CAP_POCKET = (-38.4, -31.7, -5.7, 5.7)
CAP100_ZONE = (-36.2, -32.2, 5.5, 9.5)
SCREWS = [(20.9, 20.9), (-20.9, 20.9), (-20.9, -20.9), (20.9, -20.9)]
HOLE_A = (-12.0, 18.0, 3.0)
HOLE_B = (-12.7, -26.4, 4.0)
HOLE_C = (12.7, -26.4, 4.0)          # 2026-11-30 (user): mirror of hole B, load-cell wires
HOLE_IMU = (23.0, -11.35, 1.75)
TIES = [(-10.7, -16.0), (-10.7, -20.0)]
NOTCH_D = (-35.5, -31.5, -2.5, 2.5)
ESP_POCKET = (-28.25, -9.75, -13.0, 10.0)
IMU_BOSS = (10.0, 31.0, -8.0, 8.0)
PEDESTAL = (-8.0, 8.0, -34.0, -13.0)
OVERLOAD = (-5.0, 5.0, 20.0, 32.0)
DIV_ZONE = (-28.0, -16.0, 10.6, 15.8)

# ---- wire colours -------------------------------------------------------------------------------------------
C = {
    "SYS": "#e8590c", "VIN": "#c92a2a", "GND": "#212529", "3V3": "#e6a700",
    "BATP": "#f03e3e", "BATN": "#868e96",
    "SDA": "#1971c2", "SCL": "#0c8599", "INT": "#7048e8",
    "DOUT": "#ae3ec9", "SCK": "#d6336c", "BTN": "#5c940d", "DIN": "#3b5bdb",
    "T20": "#a61e4d", "T1": "#087f5b",
    "E+": "#e03131", "E-": "#000000", "A-": "#f1f3f5", "A+": "#37b24d",
}

el5, el4, top = [], [], []        # Part 5 group (mm), Part 4 group (mm), page (px)


def f(v):
    return f"{v:.3f}".rstrip("0").rstrip(".")


# ---- primitive helpers (mm space) ---------------------------------------------------------------------------
def rect(g, b, cls, extra=""):
    x0, x1, z0, z1 = b
    g.append(f'<rect class="{cls}" x="{f(x0)}" y="{f(z0)}" width="{f(x1 - x0)}" height="{f(z1 - z0)}" {extra}/>')


def poly_shape(g, pts, cls):
    g.append(f'<polygon class="{cls}" points="{" ".join(f"{f(x)},{f(z)}" for x, z in pts)}"/>')


def circ(g, x, z, r, cls):
    g.append(f'<circle class="{cls}" cx="{f(x)}" cy="{f(z)}" r="{f(r)}"/>')


def text(g, x, z, s, size=1.15, anchor="start", cls="t", weight=None, fill=None, rot=None):
    st = f' font-weight="{weight}"' if weight else ""
    st += f' fill="{fill}"' if fill else ""
    tr = f' transform="rotate({rot} {f(x)} {f(z)})"' if rot is not None else ""
    g.append(f'<text class="{cls}" x="{f(x)}" y="{f(z)}" font-size="{f(size)}" text-anchor="{anchor}"{st}{tr}>{s}</text>')


def wire(g, pts, col, w=2.0, dash=None, outline=False):
    d = " ".join(f"{f(x)},{f(z)}" for x, z in pts)
    da = f' stroke-dasharray="{dash}"' if dash else ""
    if outline:
        g.append(f'<polyline class="w" points="{d}" stroke="#495057" stroke-width="{w + 1.6}"{da}/>')
    g.append(f'<polyline class="w" points="{d}" stroke="{col}" stroke-width="{w}"{da}/>')


def dot(g, x, z, col="#212529", r=0.42):
    g.append(f'<circle cx="{f(x)}" cy="{f(z)}" r="{f(r)}" fill="{col}"/>')


def drop(g, x, z, col):
    """Point where a wire changes level (ring = goes through the opening)."""
    g.append(f'<circle cx="{f(x)}" cy="{f(z)}" r="0.36" fill="#fff" stroke="{col}" stroke-width="1.6" '
             f'vector-effect="non-scaling-stroke"/>')


def pad(g, x, z, label, side="r", size=1.0, col="#fab005"):
    g.append(f'<rect x="{f(x - 0.6)}" y="{f(z - 0.6)}" width="1.2" height="1.2" fill="{col}" stroke="#5f3dc4" '
             f'stroke-width="0.8" vector-effect="non-scaling-stroke"/>')
    if label:
        if side in ("b", "a"):
            text(g, x, z + (1.9 if side == "b" else -1.0), label, size, "middle", cls="pl")
        else:
            dx = {"r": 1.0, "l": -1.0}[side]
            text(g, x + dx, z + 0.38, label, size, "start" if side == "r" else "end", cls="pl")


def offset_path(pts, d):
    """Polyline offset by d (mm) to the left of travel (n = (-dz, dx)), mitred at the corners."""
    out = []
    n = len(pts)
    for i in range(n):
        normals = []
        if i > 0:
            (x0, z0), (x1, z1) = pts[i - 1], pts[i]
            L = math.hypot(x1 - x0, z1 - z0)
            normals.append((-(z1 - z0) / L, (x1 - x0) / L))
        if i < n - 1:
            (x0, z0), (x1, z1) = pts[i], pts[i + 1]
            L = math.hypot(x1 - x0, z1 - z0)
            normals.append((-(z1 - z0) / L, (x1 - x0) / L))
        nx = sum(v[0] for v in normals) / len(normals)
        nz = sum(v[1] for v in normals) / len(normals)
        k = nx * nx + nz * nz
        out.append((pts[i][0] + d * nx / k, pts[i][1] + d * nz / k))
    return out


def resistor(g, a, b, ref, lab_side=1, size=1.0):
    """Wire a-b with a resistor body (IEC box) in the middle; ref text beside it."""
    (x0, z0), (x1, z1) = a, b
    L = math.hypot(x1 - x0, z1 - z0)
    ang = math.degrees(math.atan2(z1 - z0, x1 - x0))
    mx, mz = (x0 + x1) / 2, (z0 + z1) / 2
    bl = min(3.2, 0.7 * L)
    g.append(f'<g transform="translate({f(mx)} {f(mz)}) rotate({f(ang)})"><rect x="{f(-bl / 2)}" y="-0.55" '
             f'width="{f(bl)}" height="1.1" fill="#fff" stroke="#212529" stroke-width="1.4" '
             f'vector-effect="non-scaling-stroke"/></g>')
    nx, nz = -(z1 - z0) / L, (x1 - x0) / L
    text(g, mx + nx * 1.6 * lab_side, mz + nz * 1.6 * lab_side + 0.4, ref, size, "middle", cls="ref")


def cap(g, a, b, ref, lab_side=1, size=1.0, polar=False):
    """Capacitor symbol centred on segment a-b (plates across the segment)."""
    (x0, z0), (x1, z1) = a, b
    L = math.hypot(x1 - x0, z1 - z0)
    ux, uz = (x1 - x0) / L, (z1 - z0) / L
    nx, nz = -uz, ux
    mx, mz = (x0 + x1) / 2, (z0 + z1) / 2
    gap, pw = 0.32, 1.0
    p1 = (mx - ux * gap, mz - uz * gap)
    p2 = (mx + ux * gap, mz + uz * gap)
    wire(g, [a, p1], "#212529", 1.4)
    wire(g, [p2, b], "#212529", 1.4)
    for (px, pz) in (p1, p2):
        g.append(f'<line x1="{f(px - nx * pw)}" y1="{f(pz - nz * pw)}" x2="{f(px + nx * pw)}" y2="{f(pz + nz * pw)}" '
                 f'stroke="#212529" stroke-width="2.2" vector-effect="non-scaling-stroke"/>')
    if polar:
        text(g, p1[0] - ux * 0.9 + nx * 1.0, p1[1] - uz * 0.9 + nz * 1.0 + 0.3, "+", 1.0, "middle", cls="ref")
    text(g, mx + nx * 1.9 * lab_side, mz + nz * 1.9 * lab_side + 0.35, ref, size, "middle", cls="ref")


def tag(g, x, z, s, r=1.6):
    g.append(f'<circle cx="{f(x)}" cy="{f(z)}" r="{f(r)}" fill="#212529"/>')
    text(g, x, z + 0.5, s, 1.35, "middle", cls="tag")


def leader(g, pts):
    g.append(f'<polyline points="{" ".join(f"{f(x)},{f(z)}" for x, z in pts)}" fill="none" stroke="#868e96" '
             f'stroke-width="1" stroke-dasharray="3 2" vector-effect="non-scaling-stroke"/>')


# =============================================================================================================
# Shared level-change points (same coordinates on both plans)
# =============================================================================================================
A_PTS = {"SYS_esp": (-13.8, 16.4), "SYS_ring": (-14.4, 18.8), "GND_ring": (-13.3, 20.0),
         "GND_esp": (-11.4, 15.6), "IN+": (-10.2, 19.4)}
D_PTS = {"DIN": (-33.0, -1.6), "VDD": (-33.0, 0.0), "GND": (-33.0, 1.6)}
IMU_DROP = {"VCC": (22.0, -11.35), "GND": (22.5, -11.35), "SCL": (23.0, -11.35), "SDA": (23.5, -11.35),
            "INT": (24.0, -11.35)}
LC_DROP = {"E+": (13.4, -23.0), "E-": (14.2, -23.4), "A-": (15.0, -24.0), "A+": (14.8, -26.0)}
for nm, (x, z) in list(A_PTS.items()):
    assert math.hypot(x - HOLE_A[0], z - HOLE_A[1]) < HOLE_A[2] - 0.3, nm
for nm, (x, z) in LC_DROP.items():
    assert math.hypot(x - HOLE_C[0], z - HOLE_C[1]) < HOLE_C[2] - 0.3, nm

# Hole-B digital bundle (11 wires), lane order: + offset = left of travel
LANES = [  # (key, colour, label at HX/IMU/switch end)
    ("BTN_GND", C["GND"]), ("BTN_IO3", C["BTN"]),
    ("HX_GND", C["GND"]), ("HX_DT", C["DOUT"]), ("HX_VCC", C["3V3"]), ("HX_SCK", C["SCK"]),
]
NL = len(LANES)
# Part 5 centreline: trough (west-bound) -> up into hole B
CL5 = [(26.6, -12.5), (-7.8, -12.5), (-11.4, -17.2), (-11.4, -24.6)]


def lane_off(i):
    # i = 0 (first in LANES) is the northern-most lane in the trough (offset to the right of west-bound travel)
    return -(i - (NL - 1) / 2) * G


B_END = {}
for i, (key, _) in enumerate(LANES):
    B_END[key] = offset_path(CL5, lane_off(i))[-1]
for key, (x, z) in B_END.items():
    assert math.hypot(x - HOLE_B[0], z - HOLE_B[1]) < HOLE_B[2] - 0.2, (key, x, z)

# =============================================================================================================
# PART 5 plan
# =============================================================================================================
g = el5
circ(g, 0, 0, R_OUT, "body")
circ(g, 0, 0, 24.5, "under")
text(g, 0, 25.9 + 1.2, "Qi recess (underside, not wired in Tier 0)", 1.0, "middle", cls="note")
circ(g, 0, 0, 35.5, "ring")
text(g, 27.4, 27.4, "LED ring ID 71 (ring lies on top, Y 14–16.8)", 1.0, "middle", cls="ringt", rot=-45)
for b in [BATT, WELL, HX_POCKET, TROUGH, SW_BODY_POCKET, SW_FLANGE, SW_CAPSLOT, CAP_POCKET, CAP100_ZONE] + \
        CHANNELS + SW_PIN_ZONES + SW_NOTCHES:
    rect(g, b, "pocket")
poly_shape(g, TP_ZONE, "pocket")
rect(g, NOSE, "pocket")
for x, z in SCREWS:
    circ(g, x, z, 1.7, "screw")
# --- components (bodies) ---
rect(g, (-29.0, 21.0, -10.0, 10.0), "batt")
rect(g, (-29.0, -24.5, -10.0, 10.0), "pcm")
text(g, -3.0, -2.2, "LiPo TW102050", 1.7, "middle", weight="600")
text(g, -3.0, 0.2, "3.7 V · 1000 mAh · 50 × 20 × 10", 1.15, "middle")
text(g, -3.0, 2.4, "(lead end at −X assumed)", 1.0, "middle", cls="note")
text(g, -26.75, 0.4, "PCM", 1.0, "middle", cls="note", rot=-90)

rect(g, (-8.25, 8.25, 13.5, 40.5), "tp")
rect(g, (-4.5, 4.5, 34.0, 41.6), "usb")
text(g, 0, 38.6, "USB-C", 1.1, "middle", fill="#fff")
text(g, 0, 25.0, "TP4056", 1.7, "middle", weight="600")
text(g, 0, 27.2, "1 A, DW01A + 8205A", 1.1, "middle")
text(g, 0, 29.2, "(pad layout assumed,", 1.0, "middle", cls="note")
text(g, 0, 30.6, "check B0.4)", 1.0, "middle", cls="note")
TP_PADS = {"OUT+": (-6.5, 15.2), "B+": (-2.2, 15.2), "B−": (2.2, 15.2), "OUT−": (6.5, 15.2),
           "IN+": (-6.5, 33.0), "IN−": (6.5, 33.0)}

rect(g, (-17.5, 17.5, -35.75, -13.75), "hx")
text(g, 2.0, -33.2, "HX711", 1.7, "middle", weight="600")
text(g, 2.0, -31.2, "gain 128 · 10 SPS", 1.05, "middle")
HX_A = {"E+": (15.8, -18.4), "E−": (15.8, -20.9), "A−": (15.8, -23.5), "A+": (15.8, -26.0),
        "B−": (15.8, -28.5), "B+": (15.8, -31.1)}
HX_D = {"GND": (-15.8, -20.9), "DT": (-15.8, -23.5), "SCK": (-15.8, -26.0), "VCC": (-15.8, -28.5)}
text(g, -9.0, -34.3, "digital end (−X)", 1.0, "middle", cls="note")
text(g, 10.0, -34.3, "analog end (+X)", 1.0, "middle", cls="note")
text(g, 2.0, -15.2, "module turned 180° (2026-11-30)", 0.95, "middle", cls="note")

rect(g, (30.42, 34.12, -6.0, 6.0), "sw")
rect(g, (34.12, 42.32, -5.7, 5.7), "swcap")
rect(g, (36.62, 37.92, -6.5, 6.5), "sw")
text(g, 38.3, 0.4, "cap", 1.0, "middle", cls="note")
text(g, 32.3, 0.4, "SW", 1.1, "middle", weight="600", rot=-90)
SW_PINS = {"IO3": (29.0, -6.0), "GND": (29.0, 6.0)}
text(g, 34.0, -10.9, "Tare switch 12 × 12", 1.15, "middle", weight="600")
text(g, 34.0, -9.5, "(cap → +X)", 1.0, "middle", cls="note")

# Ring feed: capacitor in its pocket, pads on the ring at notch D (position assumed)
rect(g, (-38.1, -32.0, -5.5, 5.5), "c470")
text(g, -35.05, -0.2, "C2", 1.05, "middle", weight="600", fill="#fff")
text(g, -35.05, 1.2, "220µF", 0.9, "middle", fill="#fff")
RING = {"DIN": (-40.6, -2.6), "VDD": (-40.6, 0.0), "GND": (-40.6, 2.6)}

# Part 4 openings projected (dashed)
for (x, z, r), nm, (tx, tz) in [(HOLE_A, "A", (-17.2, 23.0)), (HOLE_B, "B", (-20.8, -31.5)),
                                (HOLE_C, "C", (20.8, -31.5)), (HOLE_IMU, "IMU", (30.0, -15.5))]:
    circ(g, x, z, r, "proj")
    tag(g, tx, tz, nm, 1.6 if nm != "IMU" else 2.3)
for x, z in TIES:
    circ(g, x, z, 1.1, "proj")
rect(g, NOTCH_D, "projr")
tag(g, -35.0, -9.4, "D")

# --- wires, Part 5 ---
# battery -> TP4056 through the +Z channel
wire(g, [(-26.6, 5.0), (-26.6, 10.4), (-1.2, 10.4), (-1.2, 13.6), TP_PADS["B+"]], C["BATP"], 2.2)
wire(g, [(-25.4, 5.0), (-25.4, 9.3), (1.0, 9.3), (1.0, 13.6), TP_PADS["B−"]], C["BATN"], 2.2, dash="4 2.5")
dot(g, -26.6, 5.0, C["BATP"]); dot(g, -25.4, 5.0, C["BATN"])
text(g, -24.0, 7.0, "B+ / B− (cell leads)", 1.0, cls="note")
# TP4056 -> well -> hole A
wire(g, [TP_PADS["OUT+"], (-7.0, 16.4), A_PTS["SYS_esp"]], C["SYS"])
wire(g, [TP_PADS["OUT+"], (-7.6, 18.8), A_PTS["SYS_ring"]], C["SYS"])
wire(g, [TP_PADS["OUT−"], (6.5, 14.1), (-8.4, 14.1), A_PTS["GND_esp"]], C["GND"])
wire(g, [TP_PADS["OUT−"], (7.2, 13.6), (-8.9, 13.6), (-9.6, 13.6), (-11.0, 17.6), A_PTS["GND_ring"]], C["GND"])
wire(g, [TP_PADS["IN+"], (-8.7, 33.0), (-8.7, 22.0), A_PTS["IN+"]], C["VIN"])
for k, (x, z) in A_PTS.items():
    drop(g, x, z, {"SYS_esp": C["SYS"], "SYS_ring": C["SYS"], "GND_ring": C["GND"], "GND_esp": C["GND"],
                   "IN+": C["VIN"]}[k])
text(g, 9.6, 15.4 - 2.6, "★ star GND", 1.05, "start", weight="600")
for nm, (x, z) in TP_PADS.items():
    side = "b" if nm in ("B+", "B−") else ("r" if nm in ("OUT+", "IN+") else "l")
    pad(g, x, z, nm, side, 0.95)

# load-cell leads: hole C -> analog pads (+X end)
lc_route = {"E+": [LC_DROP["E+"], (13.4, -18.4), HX_A["E+"]],
            "E-": [LC_DROP["E-"], (14.2, -20.9), HX_A["E−"]],
            "A-": [LC_DROP["A-"], (15.0, -23.5), HX_A["A−"]],
            "A+": [LC_DROP["A+"], HX_A["A+"]]}
for k, pts in lc_route.items():
    wire(g, pts, C[k], 1.9, outline=(k == "A-"))
    drop(g, *pts[0], C[k] if k != "A-" else "#495057")
wire(g, [HX_A["A−"], (17.0, -23.5)], C["A-"], 1.4, outline=True)
wire(g, [HX_A["A+"], (17.0, -26.0)], C["A+"], 1.4)
cap(g, (17.0, -23.5), (17.0, -26.0), "", 1)
leader(g, [(18.0, -24.75), (23.0, -25.6)])
text(g, 23.2, -25.9, "C6 100 nF", 1.05, "start", cls="ref")
text(g, 23.2, -24.5, "across A+/A−", 0.95, "start", cls="note")
for nm, (x, z) in HX_A.items():
    pad(g, x, z, nm, "a", 0.85, col="#dee2e6" if nm in ("B−", "B+") else "#fab005")

text(g, 30.0, -18.6, "unused", 0.95, "middle", cls="note")
# button pair -> trough -> hole B; HX711 digital pads (−X end) -> straight up hole B
entries = {
    "BTN_IO3": [SW_PINS["IO3"], (26.9, -6.0), (25.9, -6.0)],
    "BTN_GND": [SW_PINS["GND"], (26.9, 6.0), (25.2, 6.0)],
}
hx_pad = {"HX_GND": HX_D["GND"], "HX_DT": HX_D["DT"], "HX_SCK": HX_D["SCK"], "HX_VCC": HX_D["VCC"]}
for i, (key, col) in enumerate(LANES):
    lane = offset_path(CL5, lane_off(i))
    if key in hx_pad:
        px, pz = hx_pad[key]
        end = lane[-1]
        pts = [(px, pz), (end[0], pz), end]
    else:
        ent = entries[key]
        jx = ent[-1][0]
        pts = ent + [(jx, lane[0][1])] + lane[1:]
    wire(g, pts, col, 1.7)
    drop(g, *pts[-1], col)
for nm, (x, z) in HX_D.items():
    pad(g, x, z, nm, "a", 0.85)
# HX711 supply decoupling at the module: C4 10 uF and C5 100 nF in parallel, VCC pad to GND pad
wire(g, [HX_D["GND"], (-17.6, -20.9)], C["GND"], 1.4)
wire(g, [HX_D["VCC"], (-17.6, -28.5)], C["3V3"], 1.4)
cap(g, (-17.6, -20.9), (-17.6, -28.5), "", 1)
leader(g, [(-18.6, -24.7), (-23.0, -25.4)])
text(g, -23.2, -25.6, "C4 10 µF ∥", 1.0, "end", cls="ref")
text(g, -23.2, -24.2, "C5 100 nF", 1.0, "end", cls="ref")
text(g, -23.2, -22.8, "on the VCC/GND pads", 0.9, "end", cls="note")
for nm, (x, z) in SW_PINS.items():
    pad(g, x, z, "GPIO3" if nm == "IO3" else "GND", "a" if nm == "IO3" else "b", 0.95)
text(g, 27.2, 9.3, "diagonal pins", 0.95, "middle", cls="note")
text(g, 27.2, 10.5, "(always a switched pair)", 0.9, "middle", cls="note")

# ring feed: notch D drops -> ring pads; C2 / C3 across VDD-GND
wire(g, [D_PTS["DIN"], (-38.6, -1.6), RING["DIN"]], C["DIN"], 1.9)
wire(g, [D_PTS["VDD"], RING["VDD"]], C["SYS"], 1.9)
wire(g, [D_PTS["GND"], (-38.6, 1.6), RING["GND"]], C["GND"], 1.9)
for k, (x, z) in D_PTS.items():
    drop(g, x, z, {"DIN": C["DIN"], "VDD": C["SYS"], "GND": C["GND"]}[k])
wire(g, [(-36.0, 5.5), (-36.0, 6.4), (-39.4, 6.4), (-39.4, 0.0)], C["SYS"], 1.4)
wire(g, [(-34.1, 5.5), (-34.1, 9.0), (-40.0, 9.0), (-40.0, 2.6)], C["GND"], 1.4)
dot(g, -39.4, 0.0, C["SYS"], 0.3); dot(g, -40.0, 2.6, C["GND"], 0.3)
cap(g, (-37.6, 6.4), (-37.6, 9.0), "", 1)
leader(g, [(-37.0, 7.7), (-30.2, 12.2)])
text(g, -29.9, 12.6, "C3 100 nF", 1.0, "start", cls="ref")
text(g, -36.0, 4.9, "+", 1.0, "middle", cls="ref", fill="#fff")
for nm, (x, z) in RING.items():
    pad(g, x, z, "", "l", 0.9, col="#cc5de8")
leader(g, [(-41.3, -2.6), (-46.5, -6.0)])
text(g, -46.7, -8.6, "ring pads", 1.0, "end", cls="ref")
text(g, -46.7, -7.3, "DIN · VDD · GND", 0.95, "end", cls="note")
text(g, -46.7, -6.0, "(position assumed)", 0.95, "end", cls="note")

# =============================================================================================================
# PART 4 plan
# =============================================================================================================
g = el4
g.append('<clipPath id="c4"><circle cx="0" cy="0" r="39.5"/></clipPath>')
circ(g, 0, 0, 39.5, "body4")
circ(g, 0, 0, 36.5, "body4in")
circ(g, 0, 0, 35.0, "spigot")
circ(g, 0, 0, 33.0, "floor")
rect(g, (-6.6, 6.6, -40.5, -33.0), "floor", 'clip-path="url(#c4)"')         # fixed-end wall window
rect(g, (-8.5, 16.8, 32.0, 40.5), "floor", 'clip-path="url(#c4)"')          # live-end U-notch
rect(g, PEDESTAL, "boss")
circ(g, 0, -20.0, 2.75, "pocket")
text(g, 0, -15.0, "fixed pedestal", 0.95, "middle", cls="note")
rect(g, OVERLOAD, "boss")
text(g, 0, 26.4, "overload stop", 0.95, "middle", cls="note")
for x, z in SCREWS:
    circ(g, x, z, 4.5, "boss")
    circ(g, x, z, 2.1, "pocket")
rect(g, IMU_BOSS, "boss")
rect(g, ESP_POCKET, "pocket")
rect(g, DIV_ZONE, "divzone")
for (x, z, r), nm, (tx, tz) in [(HOLE_A, "A", (-9.0, 25.2)), (HOLE_B, "B", (-20.8, -31.5)),
                                (HOLE_C, "C", (20.8, -31.5)), (HOLE_IMU, "IMU", (28.6, -11.3))]:
    circ(g, x, z, r, "hole")
    tag(g, tx, tz, nm, 1.6 if nm != "IMU" else 2.3)
text(g, 28.6, -14.9, "unused", 0.95, "middle", cls="note")
for x, z in TIES:
    circ(g, x, z, 1.1, "hole")
rect(g, NOTCH_D, "hole")
tag(g, -35.6, -8.0, "D")

# load cell (above the floor, Y 22-34.7)
rect(g, (-6.35, 6.35, -40.0, 40.0), "lc", 'clip-path="url(#c4)"')
text(g, 0, 6.0, "load cell 1 kg (above floor, Y 22–34.7)", 1.1, "middle", rot=-90, weight="600")
text(g, 2.6, -36.5, "fixed end", 0.95, "middle", cls="note", rot=-90)
text(g, 2.6, 34.0, "live end", 0.95, "middle", cls="note", rot=-90)

# ESP32-C3 SuperMini (USB-C toward +Z assumed)
rect(g, (-28.0, -10.0, -12.75, 9.75), "esp")
rect(g, (-22.5, -15.5, 7.2, 10.4), "usb")
text(g, -19.0, -6.6, "ESP32-C3", 1.6, "middle", weight="600", fill="#3b2a8a")
text(g, -19.0, -4.7, "SuperMini", 1.1, "middle", fill="#3b2a8a")
text(g, -19.0, 9.1, "USB", 0.9, "middle", fill="#fff")
zc = [7.39 - 2.54 * i for i in range(8)]
ESP_E = dict(zip(["5V", "GND", "3V3", "4", "3", "2", "1", "0"], [(-11.3, z) for z in zc]))
ESP_W = dict(zip(["5", "6", "7", "8", "9", "10", "20", "21"], [(-26.7, z) for z in zc]))

# GY-521 on its boss (header along the −Z edge assumed)
rect(g, (10.0, 31.0, -8.0, 8.0), "imu")
text(g, 20.5, 2.0, "MPU-6050 GY-521", 1.4, "middle", weight="600")
text(g, 20.5, 3.6, "(header edge assumed)", 1.0, "middle", cls="note")
for x in (13.0, 28.0):
    circ(g, x, 5.5, 1.0, "pocket")
IMU_P = dict(zip(["VCC", "GND", "SCL", "SDA", "XDA", "XCL", "AD0", "INT"],
                 [(11.6 + 2.54 * i, -6.7) for i in range(8)]))

# --- wires, Part 4 ---
# IMU header -> straight to the ESP32 over the Part 4 floor, under the load cell (decided 2026-11-26)
S3 = (-9.0, 6.2)                     # IMU GND joins the SuperMini GND lead (hole A) here
imu_routes = {
    "INT": [(-9.7, -8.7), (-9.7, ESP_E["0"][1]), ESP_E["0"]],
    "VCC": [(-7.3, -9.1), (-7.3, ESP_E["3V3"][1]), ESP_E["3V3"]],
    "GND": [(-6.9, -9.5), (-6.9, S3[1]), S3],
    "SCL": [(-24.2, -9.9), (-24.2, ESP_W["5"][1]), ESP_W["5"]],
    "SDA": [(-7.7, -10.3), (-7.7, ESP_E["4"][1]), ESP_E["4"]],
}
lane_z = {"INT": -8.7, "VCC": -9.1, "GND": -9.5, "SCL": -9.9, "SDA": -10.3}
for nm, col in [("SDA", C["SDA"]), ("SCL", C["SCL"]), ("GND", C["GND"]), ("VCC", C["3V3"]), ("INT", C["INT"])]:
    x, z = IMU_P[nm]
    wire(g, [(x, z), (x, lane_z[nm])] + imu_routes[nm], col, 1.7)
g.append(f'<circle cx="{f(S3[0])}" cy="{f(S3[1])}" r="0.75" fill="#fff" stroke="#212529" stroke-width="1.6" '
         f'vector-effect="non-scaling-stroke"/>')
text(g, -7.6, 8.3, "S3", 0.9, "start", cls="ref")
leader(g, [(3.0, -9.5), (8.6, 9.2)])
text(g, 9.0, 9.6, "5 IMU wires taped flat on the floor under the cell", 0.95, cls="ref")
for nm, (x, z) in IMU_P.items():
    pad(g, x, z, nm, "b", 0.78, col="#fab005" if nm not in ("XDA", "XCL", "AD0") else "#dee2e6")
text(g, 24.3, -2.3, "XDA · XCL · AD0 n.c.", 0.95, "middle", cls="note")

# hole B digital bundle up -> splices -> ESP32 pins
CL4 = [(-11.4, -24.6), (-11.4, -22.0), (-14.6, -18.0), (-14.6, -15.2)]
starts = {}
for i, (key, col) in enumerate(LANES):
    lane = offset_path(CL4, -lane_off(i))
    assert math.dist(lane[0], B_END[key]) < 1e-6, (key, lane[0], B_END[key])
    starts[key] = (lane, col)
# S1 = GND splice (button, HX711) just north of the pocket; S2 is a plain bend for the HX711 VCC lead
S1, S2 = (-16.2, -13.9), (-13.6, -13.9)
dest = {  # key -> list of points after the bundle end
    "HX_DT": [(-17.8, -14.0), (-24.8, -14.0), (-24.8, ESP_W["7"][1]), ESP_W["7"]],
    "HX_SCK": [(-18.4, -13.6), (-25.4, -13.6), (-25.4, ESP_W["10"][1]), ESP_W["10"]],
    "BTN_IO3": [(-13.0, -14.6), (-13.2, ESP_E["3"][1]), ESP_E["3"]],
    "HX_VCC": [S2],
    "BTN_GND": [S1], "HX_GND": [S1],
}
for key, (lane, col) in starts.items():
    wire(g, lane + dest[key], col, 1.7)
    drop(g, *lane[0], col)
wire(g, [S2, (-14.4, -12.6), (-14.4, ESP_E["3V3"][1]), ESP_E["3V3"]], C["3V3"], 2.0)
wire(g, [S1, (-15.0, -12.6), (-15.0, ESP_E["GND"][1]), ESP_E["GND"]], C["GND"], 2.0)
for s, nm in ((S1, "S1"),):
    g.append(f'<circle cx="{f(s[0])}" cy="{f(s[1])}" r="0.75" fill="#fff" stroke="#212529" stroke-width="1.6" '
             f'vector-effect="non-scaling-stroke"/>')
leader(g, [(-16.9, -13.5), (-23.0, -18.4)])
text(g, -23.2, -18.5, "S1 GND splice (switch, HX711)", 1.0, "end", cls="ref")

# load-cell cable: +X face of the fixed block (seen on the part, 2026-11-30) -> hole C
# lane x west -> east by drop depth (deepest westmost) so the fan does not cross
lc4 = {"E+": (3.0, 10.4, C["E+"]), "E-": (2.0, 10.0, C["E-"]), "A-": (1.0, 9.6, C["A-"]), "A+": (0.0, 9.2, C["A+"])}
for k, (o, lx, col) in lc4.items():
    d = (o - 1.5) * 0.42
    tgt = LC_DROP[k]
    pts = [(6.35, -14.8 + d), (lx, -16.6), (lx, tgt[1]), tgt]
    wire(g, pts, col, 1.7, outline=(k == "A-"))
    drop(g, *tgt, col if k != "A-" else "#495057")
leader(g, [(6.8, -14.6), (7.6, 11.6), (8.6, 11.6)])
text(g, 9.0, 11.6, "load-cell cable exits the +X face (on the part);", 0.95, cls="ref")
text(g, 9.0, 12.9, "tape it to the floor before hole C (tie anchor is at −X)", 0.95, cls="ref")
text(g, 9.0, 14.6, "4 load-cell wires down hole C", 0.95, cls="note")
text(g, 9.0, 15.9, "twist A+/A− and E+/E− pairs", 0.95, cls="note")

# hole A: power up from the TP4056
wire(g, [A_PTS["SYS_esp"], (-13.8, 13.2), (-11.3, 10.9), ESP_E["5V"]], C["SYS"], 2.0)
wire(g, [A_PTS["GND_esp"], (-9.0, 13.0), (-9.0, ESP_E["GND"][1]), ESP_E["GND"]], C["GND"], 2.0)
wire(g, [A_PTS["SYS_ring"], (-16.2, 16.0), (-27.0, 16.0), (-30.6, 9.6), (-30.6, 0.0), D_PTS["VDD"]], C["SYS"], 2.0)
wire(g, [A_PTS["GND_ring"], (-17.0, 16.6), (-27.4, 16.6), (-31.3, 9.0), (-31.3, 1.6), D_PTS["GND"]], C["GND"], 2.0)
wire(g, [A_PTS["IN+"], (-11.8, 17.6), (-15.0, 17.6), (-15.6, 15.1), (-16.0, 15.1)], C["VIN"], 2.0)
for k, (x, z) in A_PTS.items():
    drop(g, x, z, {"SYS_esp": C["SYS"], "SYS_ring": C["SYS"], "GND_ring": C["GND"], "GND_esp": C["GND"],
                   "IN+": C["VIN"]}[k])
# taps into / out of the divider zone (R1-R7, C1 lie heat-shrunk there; see detail)
wire(g, [(-13.8, 14.0), (-16.0, 14.0)], C["SYS"], 1.6); dot(g, -13.8, 14.0, C["SYS"], 0.35)
wire(g, [(-9.0, 12.0), (-9.6, 12.0), (-12.6, 12.0), (-16.0, 12.0)], C["GND"], 1.6); dot(g, -9.0, 12.0, C["GND"], 0.35)
wire(g, [(-27.6, 10.6), (-29.8, 9.0), (-29.8, ESP_W["20"][1]), ESP_W["20"]], C["T20"], 1.7)
wire(g, [(-16.0, 11.0), (-8.2, 11.0), (-8.2, ESP_E["1"][1]), ESP_E["1"]], C["T1"], 1.7)
# GPIO6 -> R11 330 Ω -> notch D -> ring DIN
wire(g, [ESP_W["6"], (-28.9, ESP_W["6"][1]), (-28.9, -1.6), D_PTS["DIN"]], C["DIN"], 1.8)
resistor(g, (-28.9, 3.9), (-28.9, -0.6), "", 1)
leader(g, [(-29.4, 1.6), (-34.0, 9.0), (-40.2, 14.5)])
text(g, -40.4, 15.9, "R11 330 Ω", 1.05, "end", cls="ref")
for k, (x, z) in D_PTS.items():
    drop(g, x, z, {"DIN": C["DIN"], "VDD": C["SYS"], "GND": C["GND"]}[k])
text(g, -22.0, 13.6, "R1–R7, C1", 1.05, "middle", weight="600")
text(g, -22.0, 15.0, "heat-shrunk (detail ①)", 0.9, "middle", cls="note")
for nm, (x, z) in ESP_E.items():
    pad(g, x, z, nm if nm in ("5V", "GND", "3V3") else nm, "l", 0.95)
for nm, (x, z) in ESP_W.items():
    pad(g, x, z, nm, "r", 0.95, col="#fab005" if nm not in ("2", "8", "9", "21") else "#dee2e6")
pad(g, *ESP_E["2"], "", "l", 0.95, col="#dee2e6")

# =============================================================================================================
# page: titles, legends, tables, divider detail
# =============================================================================================================
def ptext(x, y, s, size=14, anchor="start", weight=None, fill="#212529", cls=""):
    st = f' font-weight="{weight}"' if weight else ""
    c = f' class="{cls}"' if cls else ""
    top.append(f'<text x="{f(x)}" y="{f(y)}" font-size="{size}" text-anchor="{anchor}" fill="{fill}"{st}{c}>{s}</text>')


ptext(60, 48, "SmartBottle Tier 0 (rev Z): harness on the CAD v4.4 plans", 26, weight="600")
ptext(60, 76, "Every wire, resistor and capacitor, drawn to scale on the two levels. Seen from above: model X → right, "
              "model Z ↓, Y toward you. Hole letters match on both plans; ○ = the wire passes through that opening.",
      14.5, fill="#495057")
ptext(60, 98, "Sources: electronics/schematics.md §1, §3.1.0, §3.3–3.7 · mechanical/v4_design_review.md §14 · "
              "scripts/build_smartbottle_v4_4.py + hole C (user, 2026-11-30). Generated by make_rev_z_harness_plan.py.",
      13, fill="#868e96")
ptext(P5[0], 140, "Level 1 · Part 5 baseplate (Y 0–14)", 19, "middle", weight="600")
ptext(P5[0], 162, "battery · TP4056 · HX711 · tare switch · ring feed", 13.5, "middle", fill="#495057")
ptext(P4[0], 140, "Level 2 · Part 4 mid-chassis floor (Y 14–16)", 19, "middle", weight="600")
ptext(P4[0], 162, "ESP32-C3 · GY-521 · load cell · divider resistors", 13.5, "middle", fill="#495057")
# axis glyph
ax, ay = 40, 200
top.append(f'<line x1="{ax}" y1="{ay}" x2="{ax + 46}" y2="{ay}" stroke="#212529" stroke-width="1.6" marker-end="url(#ar)"/>')
top.append(f'<line x1="{ax}" y1="{ay}" x2="{ax}" y2="{ay + 46}" stroke="#212529" stroke-width="1.6" marker-end="url(#ar)"/>')
ptext(ax + 52, ay + 5, "+X (switch side)", 12.5)
ptext(ax + 6, ay + 62, "+Z (USB-C / live end)", 12.5)
ptext(930, 985, "Scale: 9 px = 1 mm (Ø86 base)", 12.5, "middle", fill="#868e96")

# legend
ly = 1050
ptext(60, ly, "Wires", 16, weight="600")
leg = [("SYS = cell after PCM, ≤ 4.2 V", C["SYS"], None), ("USB 5 V (IN+ tap)", C["VIN"], None),
       ("GND (star at OUT−)", C["GND"], None), ("3V3 from SuperMini LDO", C["3V3"], None),
       ("cell B+", C["BATP"], None), ("cell B− (NOT ground)", C["BATN"], "4 2.5"),
       ("SDA → GPIO4", C["SDA"], None), ("SCL → GPIO5", C["SCL"], None), ("INT → GPIO0", C["INT"], None),
       ("HX711 DOUT → GPIO7", C["DOUT"], None), ("HX711 SCK → GPIO10", C["SCK"], None),
       ("Tare → GPIO3", C["BTN"], None), ("Ring DIN ← GPIO6", C["DIN"], None),
       ("VIN_DET tap → GPIO20", C["T20"], None), ("VBAT tap → GPIO1", C["T1"], None),
       ("Load cell E+ / E− / A− / A+", None, None)]
for i, (lab, col, da) in enumerate(leg):
    cx = 60 + (i % 4) * 430
    cy = ly + 30 + (i // 4) * 28
    if col:
        dd = f' stroke-dasharray="{da}"' if da else ""
        top.append(f'<line x1="{cx}" y1="{cy - 5}" x2="{cx + 40}" y2="{cy - 5}" stroke="{col}" stroke-width="3.2"{dd}/>')
    else:
        for j, cc in enumerate([C["E+"], C["E-"], C["A-"], C["A+"]]):
            top.append(f'<line x1="{cx + j * 10}" y1="{cy - 5}" x2="{cx + j * 10 + 8}" y2="{cy - 5}" stroke="{cc}" '
                       f'stroke-width="4"/>')
        top.append(f'<rect x="{cx + 20}" y="{cy - 7.5}" width="8" height="5" fill="none" stroke="#495057" stroke-width="0.8"/>')
    ptext(cx + 50, cy, lab, 13.5)
ly2 = ly + 30 + 4 * 28 + 4
top.append(f'<circle cx="{66}" cy="{ly2 - 5}" r="4" fill="#fff" stroke="#212529" stroke-width="1.8"/>')
ptext(80, ly2, "wire passes to the other level here", 13.5)
top.append(f'<circle cx="{496}" cy="{ly2 - 5}" r="7" fill="#212529"/>')
ptext(492, ly2 - 1, "B", 9, "middle", weight="700", fill="#fff")
ptext(510, ly2, "opening tag (same on both plans)", 13.5)
top.append(f'<rect x="{922}" y="{ly2 - 10}" width="12" height="10" fill="none" stroke="#212529" stroke-width="1.3" '
           f'stroke-dasharray="4 3"/>')
ptext(940, ly2, "Part 4 opening seen through, on the Part 5 plan", 13.5)
top.append(f'<rect x="{1352}" y="{ly2 - 10}" width="10" height="10" fill="#fab005" stroke="#5f3dc4"/>')
ptext(1370, ly2, "pad in use (grey = not connected)", 13.5)

# tables
ty = ly2 + 46


def table(x, y, title, cols, rows, widths, size=13.2, rowh=21):
    ptext(x, y, title, 16, weight="600")
    y += 26
    cx = x
    for c_, w_ in zip(cols, widths):
        ptext(cx, y, c_, 12.5, weight="600", fill="#495057")
        cx += w_
    top.append(f'<line x1="{x}" y1="{y + 6}" x2="{x + sum(widths) - 10}" y2="{y + 6}" stroke="#ced4da"/>')
    for r_ in rows:
        y += rowh
        cx = x
        for c_, w_ in zip(r_, widths):
            ptext(cx, y, c_, size)
            cx += w_
    return y


table(60, ty, "Openings: what passes where", ["Opening", "Wires (count)"],
      [["A  Ø6 (−12, 18)", "OUT+ → 5V · OUT− → GND · OUT+ → ring VDD · OUT− → ring GND · IN+ → VIN_DET (5)"],
       ["B  Ø8 (−12.7, −26.4)", "HX711 VCC, GND, DOUT, SCK · tare GPIO3, GND (6)"],
       ["C  Ø8 (12.7, −26.4)", "load cell E+, E−, A−, A+ (4), straight to the HX711 analog end (2026-11-30)"],
       ["Part 4 floor, under cell", "IMU VCC, GND, SDA, SCL, INT (5) straight to the ESP32, taped flat (≈ 5 mm below the cell)"],
       ["IMU  Ø3.5 (23, −11.35)", "not used (since 2026-11-26); may stay open"],
       ["Switch notches (+X)", "GPIO3 (−Z notch), GND (+Z notch), then battery end gap → trough"],
       ["Notch D (−33.5, 0)", "ring VDD, GND, DIN down to the ring pads (3); C2/C3 sit under it in Part 5"],
       ["Battery channel +Z", "cell B+, B− to the TP4056 (2)"],
       ["Tie anchor 2 × Ø2.2 (−X)", "not on the load-cell route any more (cable exits +X); spare"]],
      [200, 640])

table(940, ty, "Passive parts (all from the kit)", ["Ref", "Value", "Where it sits"],
      [["R1, R2", "2 × 10 kΩ", "VIN_DET top: IN+ → GPIO20 node (divider zone, Part 4)"],
       ["R3–R5", "3 × 10 kΩ", "VIN_DET bottom: GPIO20 node → GND (k = 0.600)"],
       ["R6", "10 kΩ", "VBAT top: SYS → GPIO1 node"],
       ["R7", "10 kΩ", "VBAT bottom: GPIO1 node → GND (R8–R10 deleted 2026-11-30)"],
       ["C1", "100 nF", "GPIO1 node → GND (at the divider)"],
       ["R11", "330 Ω", "in series, GPIO6 → ring DIN (near notch D)"],
       ["C2, C3", "220 µF + 100 nF", "ring VDD (+) – GND (−), pocket under notch D (Part 5)"],
       ["C4, C5", "10 µF + 100 nF", "HX711 VCC–GND, at the module pads"],
       ["C6", "100 nF", "across A+/A− at the HX711 pads (input filter)"]],
      [80, 140, 580])

# divider detail (schematic), page coordinates
dy = ty + 250
ptext(60, dy, "① Divider detail: two sealed 3-lead modules in the zone X −28…−16, Z 10.6–15.8 on Part 4", 16, weight="600")


def hres(x, y, lab, val):
    top.append(f'<rect x="{x}" y="{y - 7}" width="44" height="14" fill="#fff" stroke="#212529" stroke-width="1.5"/>')
    ptext(x + 22, y - 12, lab, 11.5, "middle", weight="600")
    ptext(x + 22, y + 24, val, 11, "middle", fill="#495057")


def hline(x0, x1, y, col, w=2.4):
    top.append(f'<line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke="{col}" stroke-width="{w}"/>')


def vline(x, y0, y1, col, w=2.4):
    top.append(f'<line x1="{x}" y1="{y0}" x2="{x}" y2="{y1}" stroke="{col}" stroke-width="{w}"/>')


def node(x, y, col="#212529"):
    top.append(f'<circle cx="{x}" cy="{y}" r="4" fill="{col}"/>')


# row 1: VIN_DET
y1 = dy + 52
ptext(60, y1 + 5, "IN+ (USB 5 V)", 13.5, weight="600", fill=C["VIN"])
hline(170, 200, y1, C["VIN"])
hres(200, y1, "R1", "10 kΩ"); hline(244, 270, y1, "#212529")
hres(270, y1, "R2", "10 kΩ"); hline(314, 360, y1, C["T20"]); node(360, y1, C["T20"])
hline(360, 390, y1, "#212529")
hres(390, y1, "R3", "10 kΩ"); hline(434, 460, y1, "#212529")
hres(460, y1, "R4", "10 kΩ"); hline(504, 530, y1, "#212529")
hres(530, y1, "R5", "10 kΩ"); hline(574, 600, y1, C["GND"])
ptext(606, y1 + 5, "GND", 13.5, weight="600")
vline(360, y1, y1 + 40, C["T20"]); ptext(368, y1 + 46, "→ GPIO20  (k = 0.600: 4.75–5.5 V in → 2.85–3.30 V; ±5 % worst ≤ 3.43 V, abs max 3.6 V)", 12.5)
# row 2: VBAT
y2 = y1 + 92
ptext(60, y2 + 5, "SYS (at 5V pin)", 13.5, weight="600", fill=C["SYS"])
hline(178, 200, y2, C["SYS"])
x = 200
for i, lab in enumerate(["R6"]):
    hres(x, y2, lab, "10 kΩ"); hline(x + 44, x + 60, y2, "#212529"); x += 60
hline(x - 16, x + 20, y2, C["T1"]); node(x + 20, y2, C["T1"]); xn = x + 20
x = xn + 20
hline(xn, x, y2, "#212529")
for lab in ["R7"]:
    hres(x, y2, lab, "10 kΩ"); hline(x + 44, x + 60, y2, "#212529"); x += 60
hline(x - 16, x + 10, y2, C["GND"]); ptext(x + 16, y2 + 5, "GND", 13.5, weight="600")
vline(xn, y2, y2 + 66, C["T1"]); ptext(xn + 8, y2 + 72, "→ GPIO1  (VBAT ÷ 2, 5 kΩ source)", 12.5)
# C1 from the GPIO1 node to GND, hung below the bottom resistors
cxp = xn + 250
node(xn, y2 + 40, C["T1"])
top.append(f'<line x1="{xn}" y1="{y2 + 40}" x2="{cxp}" y2="{y2 + 40}" stroke="{C["T1"]}" stroke-width="2"/>')
top.append(f'<line x1="{cxp}" y1="{y2 + 40}" x2="{cxp}" y2="{y2 + 48}" stroke="#212529" stroke-width="1.6"/>')
top.append(f'<line x1="{cxp - 10}" y1="{y2 + 48}" x2="{cxp + 10}" y2="{y2 + 48}" stroke="#212529" stroke-width="2.6"/>')
top.append(f'<line x1="{cxp - 10}" y1="{y2 + 54}" x2="{cxp + 10}" y2="{y2 + 54}" stroke="#212529" stroke-width="2.6"/>')
top.append(f'<line x1="{cxp}" y1="{y2 + 54}" x2="{cxp}" y2="{y2 + 62}" stroke="#212529" stroke-width="1.6"/>')
ptext(cxp + 16, y2 + 55, "C1 100 nF", 11.5, weight="600")
ptext(cxp, y2 + 78, "GND", 12.5, "middle", weight="600")

# notes
ny = dy
nx = 940
ptext(nx, ny, "Check before soldering", 16, weight="600")
notes = [
    "• Flash with the battery switch OFF (backfeed, §3.2); charge only with it ON.",
    "• Never tie cell B− to GND: it bypasses the cell protection.",
    "• Twist A+/A− as one pair and E+/E− as another. Analog (hole C, +X)",
    "   and digital (hole B, −X) are now on opposite ends of the HX711.",
    "• Load-cell leads ≤ 80 mm, uncoiled; solder (no Dupont) at the HX711.",
    "• S1 joins the switch + HX711 GND by the SuperMini; S3 puts the IMU GND",
    "   on the SuperMini GND lead. The 3V3 pad takes the HX711 + IMU VCC.",
    "• IMU wires lie flat on the Part 4 floor under the cell (floor Y 16, cell",
    "   underside Y 22): tape them down so none can touch the cell.",
    "• HX711 GND returns up hole B to S1 at the SuperMini (decided 2026-11-26,",
    "   §3.4); if B9 shows noise, add a separate lead to OUT− in Part 5.",
    "• Assumed, not measured: module pad layouts, SuperMini USB toward +Z,",
    "   GY-521 header on its −Z edge, cell lead end, ring pad position.",
    "   If a real layout differs, keep the opening",
    "   assignments and re-route locally.",
]
for i, s in enumerate(notes):
    ptext(nx, ny + 30 + i * 21, s, 13.2, fill="#343a40")

# =============================================================================================================
css = """
text { font-family: 'Segoe UI', Arial, sans-serif; }
.t { fill: #212529; } .pl { fill: #212529; font-weight: 600; } .note { fill: #868e96; font-style: italic; }
.ref { fill: #212529; font-weight: 600; } .tag { fill: #fff; font-weight: 700; } .ringt { fill: #9c36b5; }
.body { fill: #e9ecef; stroke: #495057; stroke-width: 1.6; vector-effect: non-scaling-stroke; }
.body4 { fill: #dee2e6; stroke: #495057; stroke-width: 1.6; vector-effect: non-scaling-stroke; }
.body4in { fill: #e9ecef; stroke: #adb5bd; stroke-width: 1; vector-effect: non-scaling-stroke; }
.spigot { fill: #ced4da; stroke: #868e96; stroke-width: 1; vector-effect: non-scaling-stroke; }
.floor { fill: #f1f3f5; stroke: #868e96; stroke-width: 1; vector-effect: non-scaling-stroke; }
.pocket { fill: #ffffff; stroke: #868e96; stroke-width: 1; vector-effect: non-scaling-stroke; }
.boss { fill: #dee2e6; stroke: #868e96; stroke-width: 1; vector-effect: non-scaling-stroke; }
.under { fill: none; stroke: #adb5bd; stroke-width: 1; stroke-dasharray: 2 3; vector-effect: non-scaling-stroke; }
.ring { fill: none; stroke: #cc5de8; stroke-width: 1.2; stroke-dasharray: 6 4; vector-effect: non-scaling-stroke; }
.screw { fill: #adb5bd; stroke: #495057; stroke-width: 1; vector-effect: non-scaling-stroke; }
.proj { fill: none; stroke: #212529; stroke-width: 1.3; stroke-dasharray: 4 3; vector-effect: non-scaling-stroke; }
.projr { fill: none; stroke: #212529; stroke-width: 1.3; stroke-dasharray: 4 3; vector-effect: non-scaling-stroke; }
.hole { fill: #ffffff; stroke: #212529; stroke-width: 1.6; vector-effect: non-scaling-stroke; }
.divzone { fill: #fff9db; stroke: #f08c00; stroke-width: 1; stroke-dasharray: 3 2; vector-effect: non-scaling-stroke; }
.batt { fill: #fff3bf; stroke: #e67700; stroke-width: 1.2; vector-effect: non-scaling-stroke; }
.pcm { fill: #ffe066; stroke: #e67700; stroke-width: 1; vector-effect: non-scaling-stroke; }
.tp { fill: #d0ebff; stroke: #1864ab; stroke-width: 1.2; vector-effect: non-scaling-stroke; }
.usb { fill: #495057; stroke: #212529; stroke-width: 1; vector-effect: non-scaling-stroke; }
.hx { fill: #d3f9d8; stroke: #2b8a3e; stroke-width: 1.2; vector-effect: non-scaling-stroke; }
.sw { fill: #343a40; stroke: #212529; stroke-width: 1; vector-effect: non-scaling-stroke; }
.swcap { fill: #868e96; stroke: #212529; stroke-width: 1; vector-effect: non-scaling-stroke; }
.c470 { fill: #364fc7; stroke: #1c2a7a; stroke-width: 1; vector-effect: non-scaling-stroke; }
.lc { fill: #adb5bd; fill-opacity: 0.35; stroke: #495057; stroke-width: 1.2; stroke-dasharray: 6 3;
      vector-effect: non-scaling-stroke; }
.esp { fill: #e5dbff; stroke: #5f3dc4; stroke-width: 1.2; vector-effect: non-scaling-stroke; }
.imu { fill: #ffe8cc; stroke: #d9480f; stroke-width: 1.2; vector-effect: non-scaling-stroke; }
.w { fill: none; stroke-linejoin: round; stroke-linecap: round; vector-effect: non-scaling-stroke; }
"""


def group(c, items):
    return f'<g transform="translate({f(c[0])} {f(c[1])}) scale({f(S)})">\n' + "\n".join(items) + "\n</g>"


svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs><style>{css}</style>
<marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
<path d="M0,0 L10,5 L0,10 z" fill="#212529"/></marker></defs>
<rect width="{W}" height="{H}" fill="#ffffff"/>
{group(P5, el5)}
{group(P4, el4)}
{chr(10).join(top)}
</svg>
"""
OUT.write_text(svg, encoding="utf-8")
print("wrote", OUT, len(svg), "bytes")
