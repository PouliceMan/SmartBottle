"""
build_smartbottle_v3.py
=======================
SmartBottle Collet-Collar Architecture v3.0 (SolidWorks, via the local SolidWorksMCP package).

Keeps the v2 architecture (Ø79 mid-chassis, cradle with skirt + threaded collet fingers,
threaded clamp collar) and fixes the v2 execution bugs:

  [1] Threads are now RIGHT-HAND. v2 used InsertHelix(Clockwise=True), which was probed to
      produce a left-hand helix in this Y-up setup. Tooth profiles now sit at the helix start
      point (+Z), and the collar groove helix is phase-matched to the cradle tooth helix.
  [2] Parts 2/4/5 re-stacked so the Ø86/Ø72 WS2812B ring has a home: it sits on Part 5 under
      the Part 2 diffuser, and Part 4 drops a Ø71 spigot through the ring ID onto Part 5.
  [3] Part 5 is 10 mm (spec) so a 6.2 mm LiPo pocket and the Qi pocket fit; TP4056 pocket
      sized to the real 17.3 x 28.15 mm module; USB-C + tare button cut radially in the side wall.
  [4] Load path: fixed-end pedestal and live-end cradle boss stop 1 mm short of the load-cell
      centre so neither support bridges the strain zone.
  [5] Part 4 interior completed: IMU boss + pins, MCU pocket, ERM pocket, insert bosses for the
      Part 5 screws, wire pass-throughs.
  [6] Cradle: skirt shortened to clear the diffuser, load-cell boss gets counterbored M3 holes.
  [7] Assembly: components placed by exact transforms, revolved stack mated coaxially,
      interference check + two section views.

Coordinate facts (probed live, see mechanical/scripts/tests notes):
  Top-type plane sketch  (x, y) -> model (X, -Z), extrudes +Y
  Front-type plane sketch(x, y) -> model (X,  Y), extrudes +Z
  Right-type plane sketch(x, y) -> model (-Z, Y), extrudes +X
  InsertHelix on a Top-type circle starts at model +Z; Clockwise=False => right-hand thread.

Usage:  python build_smartbottle_v3.py [cots] [part5] [part2] [part4] [part1] [part1b] [asm]
        (no args = everything)
"""

import os
import sys
import re
import shutil
import math
import json
import types
from pathlib import Path

import pythoncom
import win32com.client

sys.stdout.reconfigure(encoding='utf-8')

SW_MCP_APP = r"C:\Users\poulv\AppData\Local\SolidWorksMCP\app"
if SW_MCP_APP not in sys.path:
    sys.path.append(SW_MCP_APP)

from server import SolidWorksMCPServer
from solidworks.selection_helpers import make_callout

BASE_DIR = Path(__file__).resolve().parents[2]
CAD_DIR = BASE_DIR / "mechanical" / "cad_models"
COTS_DIR = CAD_DIR / "cots"
EXPORTS_V3 = CAD_DIR / "exports" / "v3"
INSP_V3 = EXPORTS_V3 / "inspection"
# SolidWorks cannot write PNGs to paths longer than MAX_PATH (the inspection path is ~260
# chars), so views are rendered to a short temp folder and copied over with a \?\ path.
TMP_INSP = Path(os.environ.get("TEMP", r"C:\Temp")) / "sbv3_insp"
for d in (EXPORTS_V3, INSP_V3, TMP_INSP):
    d.mkdir(parents=True, exist_ok=True)

PREFIX = "SmartBottle_v3.0"

# ── Assembly Z-stack (model Y, mm) ─────────────────────────────────────────
H_BASE = 10.0                       # Part 5 height
H_LED = 2.8                         # WS2812B ring
H_DIFF = 3.0                        # Part 2 diffuser
Y_LED = H_BASE                      # 10.0
Y_DIFF = Y_LED + H_LED              # 12.8
Y_P4 = H_BASE                       # 10.0  Part 4 spigot sits on Part 5
SPIGOT_H = H_LED + H_DIFF           # 5.8   Part 4 flange underside rests on diffuser top
Y_LOADCELL = Y_P4 + 2.0 + 12.0      # 24.0  floor + pedestal
Y_P1 = Y_LOADCELL + 6.0 - 17.0      # 13.0  cradle boss bottom (local 17) on load-cell top
Y_P1B = Y_P1 + 25.0                 # 38.0  collar on cradle shoulder (local 25)

# M3 screws Part 5 -> Part 4 inserts: PCD 59 mm, model (X, Z)
SCREWS_XZ = [(0.0, -29.5), (25.548, 14.75), (-25.548, 14.75)]

THREAD_PITCH = 4.0


# ── COM / MCP helpers ──────────────────────────────────────────────────────

def P(obj, name, *a):
    """Late-bound member that may bind as a property or a 0-arg method (see com_utils.com_prop)."""
    v = getattr(obj, name)
    if isinstance(v, types.MethodType):
        v = v(*a)
    return v


class Builder:
    def __init__(self, server, exports=EXPORTS_V3, insp=INSP_V3):
        self.s = server
        self.app = server.connection.app
        self.exports = exports
        self.insp = insp
        for d in (exports, insp):
            d.mkdir(parents=True, exist_ok=True)

    # -- raw tool access -------------------------------------------------
    def t(self, name, args=None):
        return self.s._route_tool(name, args or {})

    @property
    def doc(self):
        return self.app.ActiveDoc

    # -- sketch helpers (all coordinates in SKETCH space) ------------------
    def sketch(self, plane):
        self.t("solidworks_create_sketch", {"plane": plane})
        self.doc.SketchManager.AddToDB = True   # no inference snapping on short segments

    def done(self):
        self.doc.SketchManager.AddToDB = False
        self.t("solidworks_exit_sketch")

    def poly(self, pts, close=True):
        seq = list(pts) + ([pts[0]] if close else [])
        for (x1, y1), (x2, y2) in zip(seq, seq[1:]):
            self.t("solidworks_sketch_line", {"x1": x1, "y1": y1, "x2": x2, "y2": y2})

    def rect(self, cx, cy, w, h):
        self.t("solidworks_sketch_rectangle", {"width": w, "height": h, "centerX": cx, "centerY": cy})

    def circle(self, cx, cy, r):
        self.t("solidworks_sketch_circle", {"centerX": cx, "centerY": cy, "radius": r})

    def plane(self, offset, ref="Top"):
        out = self.t("solidworks_ref_plane", {"type": "OFFSET", "referencePlane": ref, "offset": offset})
        m = re.search(r"Reference plane '([^']+)'", out)
        if not m:
            raise RuntimeError(f"ref plane not created: {out}")
        return m.group(1)

    def revolve(self, profile, y_max):
        self.sketch("Front")
        self.t("solidworks_sketch_centerline", {"x1": 0.0, "y1": -5.0, "x2": 0.0, "y2": y_max + 5.0})
        self.poly(profile, close=False)
        self.done()
        self.t("solidworks_revolve", {"angle": 360.0})

    def extrude(self, depth, reverse=False):
        self.t("solidworks_create_extrusion", {"depth": depth, "reverse": reverse, "merge": True})

    def cut(self, depth, reverse=False, through=False):
        """Cut-extrude the active sketch. On Top-type planes reverse=False cuts DOWN (-Y) and
        reverse=True cuts UP; the MCP only flips when the first direction removes nothing."""
        args = {"depth": depth, "reverse": reverse}
        if through:
            args["endCondition"] = "THROUGH_ALL"
        out = self.t("solidworks_create_cut_extrusion", args)
        return re.search(r"Cut-extrusion '([^']+)'", out).group(1)

    # -- threads --------------------------------------------------------------
    def last_feature(self, type_keyword):
        found = None
        f = P(self.doc, "FirstFeature")
        while f is not None:
            if type_keyword in str(P(f, "GetTypeName2")).lower():
                found = f
            f = P(f, "GetNextFeature")
        return found

    def helix(self, sketch_name, height, pitch):
        """Right-hand helix (Clockwise=False) from a circle sketch, defined by height + pitch."""
        doc = self.doc
        doc.ClearSelection2(True)
        doc.FeatureByName(sketch_name).Select2(False, 0)
        doc.InsertHelix(False, False, False, False, 2, height / 1000.0, pitch / 1000.0,
                        height / pitch, 0.0, 0.0)
        h = self.last_feature("helix")
        if h is None:
            raise RuntimeError("helix was not created")
        return h.Name

    def latest_sketch_name(self):
        f = self.last_feature("profilefeature")
        return f.Name

    def sweep(self, profile_sketch, path_name, cut):
        doc = self.doc
        doc.ClearSelection2(True)
        callout = make_callout()
        doc.Extension.SelectByID2(profile_sketch, "SKETCH", 0, 0, 0, False, 1, callout, 0)
        doc.Extension.SelectByID2(path_name, "REFERENCECURVES", 0, 0, 0, True, 4, callout, 0)
        if cut:
            feat = doc.FeatureManager.InsertCutSwept5(
                False, False, 0, False, False, False, True,
                0, 0.0, 0.0, False, 0, 0, False, 0.0, False, True,
                0, 0, 0, 0, 0)
        else:
            feat = doc.FeatureManager.InsertProtrusionSwept4(
                False, False, 0, False, False, 0, 0.0, 0.0, False,
                True, True, True, 0, 0, False, 0.0, False, 0, 0, 0)
        if feat is None:
            raise RuntimeError(f"sweep ({'cut' if cut else 'boss'}) along {path_name} failed")
        return feat.Name

    def capture(self, views, prefix):
        self.t("solidworks_capture_views", {"views": views, "outputDir": str(TMP_INSP), "prefix": prefix})
        for png in TMP_INSP.glob(f"{prefix}_*.png"):
            shutil.copy(str(png), "\\\\?\\" + str(self.insp / png.name))
            png.unlink()

    # -- finishing ------------------------------------------------------------
    def appearance(self, rgb, transparency=0.0):
        try:
            r, g, b = rgb
            self.doc.MaterialPropertyValues = win32com.client.VARIANT(
                pythoncom.VT_ARRAY | pythoncom.VT_R8,
                [r, g, b, 0.5, 0.8, 0.4, 0.3, transparency, 0.0])
        except Exception as e:
            print(f"   [!] appearance not applied: {e}")

    def hide_reference_geometry(self):
        doc = self.doc
        f = P(doc, "FirstFeature")
        while f is not None:
            typ = str(P(f, "GetTypeName2"))
            try:
                if typ in ("ProfileFeature", "3DProfileFeature"):
                    doc.ClearSelection2(True)
                    f.Select2(False, 0)
                    doc.BlankSketch()
                elif typ in ("RefPlane", "Helix", "RefAxis", "RefPoint", "OriginProfileFeature"):
                    doc.ClearSelection2(True)
                    f.Select2(False, 0)
                    doc.BlankRefGeom()
            except Exception:
                pass
            f = P(f, "GetNextFeature")
        doc.ClearSelection2(True)
        try:
            doc.ViewDisplayShaded()
        except Exception:
            pass

    def report(self, label):
        """Print body count, bounding box and volume so each build step can be sanity-checked."""
        doc = self.doc
        bodies = doc.GetBodies2(0, True) or []
        vol = None
        try:
            mp = json.loads(self.t("solidworks_get_mass_properties"))
            vol = mp.get("volume_mm3") or mp.get("volume")
        except Exception:
            pass
        for body in bodies:
            raw = body.GetBodyBox() or doc.GetPartBox(True)
            box = [round(v * 1000, 2) for v in raw]
            print(f"   [check] {label}: bbox X[{box[0]}, {box[3]}] Y[{box[1]}, {box[4]}] Z[{box[2]}, {box[5]}]")
        print(f"   [check] {label}: {len(bodies)} solid bod{'y' if len(bodies) == 1 else 'ies'}, volume={vol}")
        bad = []
        f = P(doc, "FirstFeature")
        while f is not None:
            try:
                code = f.GetErrorCode2()
                code = code[0] if isinstance(code, tuple) else code
                if code:
                    bad.append((f.Name, code))
            except Exception:
                pass
            f = P(f, "GetNextFeature")
        if bad:
            print(f"   [!!] features with rebuild errors: {bad}")
        return bodies

    def save_part(self, name, views, rgb=(0.8, 0.8, 0.8), transparency=0.0):
        self.appearance(rgb, transparency)
        self.doc.ForceRebuild3(False)
        self.report(name)
        self.hide_reference_geometry()
        target = CAD_DIR / f"{name}.SLDPRT"
        for p in (target, self.exports / f"{name}.STEP", self.exports / f"{name}.STL"):
            if p.exists():
                p.unlink()
            self.t("solidworks_save_document", {"path": str(p)})
        self.capture(views, name.replace(".", ""))
        self.t("solidworks_close_document")
        print(f"   [DONE] {target.name}")


def sk_top(x, z):
    """Model (X, Z) -> sketch (x, y) on a Top-type plane."""
    return x, -z


# ═══════════════════════════════════════════════════════════════════════════
# COTS placeholders that do not exist yet (existing COTS parts are reused)
# ═══════════════════════════════════════════════════════════════════════════
def build_cots(b: Builder):
    print("\n=== COTS placeholders ===")

    def new(name):
        target = COTS_DIR / f"{name}.SLDPRT"
        if target.exists():
            print(f"   [skip] {name} exists")
            return None
        b.t("solidworks_new_part")
        return target

    def finish(target, rgb):
        b.appearance(rgb)
        b.doc.ForceRebuild3(False)
        b.report(target.stem)
        b.hide_reference_geometry()
        b.t("solidworks_save_document", {"path": str(target)})
        b.t("solidworks_close_document")

    # WS2812B 24-LED ring, OD 86 / ID 72 / 2.8 mm (DeviceMart 1326932)
    tgt = new("COTS_WS2812B_Ring_86x72")
    if tgt:
        b.sketch("Top"); b.circle(0, 0, 43.0); b.circle(0, 0, 36.0); b.done()
        b.extrude(H_LED)
        finish(tgt, (0.15, 0.55, 0.25))

    # GY-521 MPU-6050 board 21 x 16 x 3 with 2 x Ø2.2 holes matching the Part 4 pins
    tgt = new("COTS_MPU6050_GY521_Box")
    if tgt:
        b.sketch("Top"); b.rect(0, 0, 21.0, 16.0); b.done()
        b.extrude(3.0)
        b.sketch("Top")
        for x in (-7.5, 7.5):
            b.circle(*sk_top(x, 5.5), 1.1)
        b.done()
        b.cut(3.0)
        finish(tgt, (0.1, 0.3, 0.7))

    # 1027 coin ERM motor Ø10 x 2.7
    tgt = new("COTS_ERM_1027")
    if tgt:
        b.sketch("Top"); b.circle(0, 0, 5.0); b.done()
        b.extrude(2.7)
        finish(tgt, (0.75, 0.75, 0.75))


# ═══════════════════════════════════════════════════════════════════════════
# PART 5 — BASEPLATE (OD 86, H 10)
# ═══════════════════════════════════════════════════════════════════════════
def build_part5(b: Builder):
    name = f"{PREFIX}_Part5_Baseplate"
    print(f"\n=== {name} ===")
    b.t("solidworks_new_part")

    b.revolve([(0, 0), (42.0, 0), (43.0, 1.0), (43.0, H_BASE), (0, H_BASE), (0, 0)], H_BASE)
    top = b.plane(H_BASE)

    # LiPo 50 x 34 x 5.5 pouch: pocket 52 x 36 x 6.2, shifted -Z to make room for the TP4056
    b.sketch(top); b.rect(*sk_top(0, -6.0), 52.0, 36.0); b.done()
    b.cut(6.2, reverse=True)

    # TP4056 module 17.3 x 28.15 x 3.8: pocket 18.5 x 28.5 x 6.2 running radially to the +Z wall
    b.sketch(top); b.rect(*sk_top(0, 27.25), 18.5, 28.5); b.done()
    b.cut(6.2, reverse=True)

    # Tactile switch pocket behind the +X button port (open to the top, closed by the LED ring)
    b.sketch(top); b.rect(*sk_top(35.0, 0), 8.0, 8.0); b.done()
    b.cut(9.0, reverse=True)

    # Qi receiver coil Ø48 x 1.2: Ø49 x 1.5 pocket from the underside
    b.sketch("Top"); b.circle(0, 0, 24.5); b.done()
    b.cut(1.5)

    # Non-slip ring groove Ø80 mean, 2.5 wide, 1.2 deep (underside)
    b.sketch("Top"); b.circle(0, 0, 40.5); b.circle(0, 0, 38.0); b.done()
    b.cut(1.2)

    # 3 x M3 clearance holes (PCD 59) + Ø6.5 x 1.8 head recesses from the underside
    b.sketch(top)
    for x, z in SCREWS_XZ:
        b.circle(*sk_top(x, z), 1.7)
    b.done()
    b.cut(H_BASE, reverse=True, through=True)
    b.sketch("Top")
    for x, z in SCREWS_XZ:
        b.circle(*sk_top(x, z), 3.25)
    b.done()
    b.cut(1.8)

    # USB-C port: radial window through the +Z wall into the TP4056 pocket
    # (offset planes only with positive offsets: a reversed offset silently lands at 0)
    front_out = b.plane(46.0, ref="Front")                         # plane at Z = +46
    b.sketch(front_out); b.rect(0.0, 7.0, 9.5, 4.0); b.done()
    b.cut(7.0, reverse=True)

    # Tare button port Ø7.2 through the +X wall into the switch pocket
    right_out = b.plane(46.0, ref="Right")                         # plane at X = +46
    b.sketch(right_out); b.circle(0.0, 5.0, 3.6); b.done()
    b.cut(8.0, reverse=True)

    b.save_part(name, ["ISOMETRIC", "TOP", "BOTTOM"], rgb=(0.50, 0.53, 0.58))


# ═══════════════════════════════════════════════════════════════════════════
# PART 2 — DIFFUSER / LIGHT-GUIDE RING (OD 86, ID 72, H 3)
# ═══════════════════════════════════════════════════════════════════════════
def build_part2(b: Builder):
    name = f"{PREFIX}_Part2_DiffuserRing"
    print(f"\n=== {name} ===")
    b.t("solidworks_new_part")
    # 1.5 x 45° TIR prism on the outer top edge turns upward LED light radially outward
    b.revolve([(36.0, 0), (43.0, 0), (43.0, 1.5), (41.5, H_DIFF), (36.0, H_DIFF), (36.0, 0)], H_DIFF)
    b.save_part(name, ["ISOMETRIC", "FRONT"], rgb=(0.85, 0.95, 1.0), transparency=0.35)


# ═══════════════════════════════════════════════════════════════════════════
# PART 4 — MID-CHASSIS (OD 79, H 24, Ø71 spigot through the LED ring)
# ═══════════════════════════════════════════════════════════════════════════
def build_part4(b: Builder):
    name = f"{PREFIX}_Part4_MidChassis"
    print(f"\n=== {name} ===")
    b.t("solidworks_new_part")

    b.revolve([
        (0, 0), (35.5, 0),                 # spigot OD 71 (0.5 radial clearance in the Ø72 ring ID)
        (35.5, SPIGOT_H), (39.5, SPIGOT_H),  # flange underside rests on the diffuser top
        (39.5, 24.0), (36.5, 24.0),        # OD 79 wall, 3 mm
        (36.5, SPIGOT_H + 2.0), (33.5, SPIGOT_H + 2.0),
        (33.5, 2.0), (0, 2.0), (0, 0),     # 2 mm floor
    ], 24.0)

    floor = b.plane(2.0)
    ped_top = b.plane(14.0)
    rim = b.plane(24.0)

    # Load-cell fixed-end pedestal: X ±8, Z +1..+22 (stops 1 mm short of the cell centre)
    b.sketch(floor); b.rect(*sk_top(0, 11.5), 16.0, 21.0); b.done()
    b.extrude(12.0)
    # 2 x M3 heat-set insert pilots Ø4.2 x 6 at the load-cell hole pitch (Z 3.5 / 18.5)
    b.sketch(ped_top)
    for z in (3.5, 18.5):
        b.circle(*sk_top(0, z), 2.1)
    b.done()
    b.cut(6.0, reverse=True)

    # Overload stop under the live end: top 0.35 mm below the load-cell underside
    b.sketch(floor); b.rect(*sk_top(0, -11.0), 14.0, 16.0); b.done()
    b.extrude(11.65)

    # Insert bosses Ø9 for the Part 5 screws (merged into the spigot wall); Ø4.2 x 6 pilots from below
    b.sketch(floor)
    for x, z in SCREWS_XZ:
        b.circle(*sk_top(x, z), 4.5)
    b.done()
    b.extrude(4.5)
    b.sketch("Top")
    for x, z in SCREWS_XZ:
        b.circle(*sk_top(x, z), 2.1)
    b.done()
    b.cut(6.0)

    # IMU registration boss 21 x 16 x 3 with 2 x Ø2 locating pins (15 mm pitch)
    b.sketch(floor); b.rect(*sk_top(20.5, 0), 21.0, 16.0); b.done()
    b.extrude(3.0)
    imu_top = b.plane(5.0)
    b.sketch(imu_top)
    for x in (13.0, 28.0):
        b.circle(*sk_top(x, 5.5), 1.0)
    b.done()
    b.extrude(3.0)

    # ERM coin motor: Ø14 boss, Ø10.2 x 2.8 press-fit pocket
    b.sketch(floor); b.circle(*sk_top(16.0, 23.0), 7.0); b.done()
    b.extrude(4.8)
    erm_top = b.plane(6.8)
    b.sketch(erm_top); b.circle(*sk_top(16.0, 23.0), 5.1); b.done()
    b.cut(2.8, reverse=True)

    # ESP32-C3 SuperMini registration pocket 18.5 x 23 x 1
    b.sketch(floor); b.rect(*sk_top(-19.0, -1.5), 18.5, 23.0); b.done()
    b.cut(1.0, reverse=True)

    # Wire pass-throughs: Ø8 floor hole above the TP4056/LiPo, LED-ring notch in the spigot
    b.sketch("Top"); b.circle(*sk_top(0, 27.0), 4.0); b.done()
    b.cut(2.0)
    b.sketch("Top"); b.rect(*sk_top(-34.0, 0), 4.0, 5.0); b.done()
    b.cut(3.0)

    # 2 x anti-rotation keyways for the cradle keys (from the top rim, 15 deep)
    b.sketch(rim)
    for x in (39.5, -39.5):
        b.rect(x, 0, 3.0, 4.0)
    b.done()
    b.cut(15.0, reverse=True)

    b.save_part(name, ["ISOMETRIC", "TOP", "BOTTOM"], rgb=(0.78, 0.80, 0.84))


# ═══════════════════════════════════════════════════════════════════════════
# PART 1 — FLOATING CRADLE (skirt + tumbler well + threaded collet fingers)
# ═══════════════════════════════════════════════════════════════════════════
def build_part1(b: Builder):
    name = f"{PREFIX}_Part1_Cradle"
    print(f"\n=== {name} ===")
    b.t("solidworks_new_part")

    b.revolve([
        (0, 22.0), (40.5, 22.0),          # floor underside -> skirt inner face (1.0 gap over Ø79)
        (40.5, 5.0), (43.0, 5.0),         # skirt bottom (asm Y 18, 2.2 above the diffuser)
        (43.0, 25.0), (39.0, 25.0),       # outer skirt -> collar shoulder
        (39.0, 34.0), (38.3, 35.0),       # thread root -> collet shaft
        (38.3, 44.0), (38.5, 45.5),       # shaft -> crown pad
        (38.0, 47.0), (37.2, 47.0),       # tip cone -> finger top
        (37.2, 25.0), (0, 25.0), (0, 22.0),  # tumbler bore Ø74.4, flat floor
    ], 47.0)

    shoulder = b.plane(25.0)
    tip = b.plane(47.0)
    floor_under = b.plane(22.0)
    key_top = b.plane(18.0)
    boss_bottom = b.plane(17.0)

    # Right-hand trapezoidal thread, P4, 2.25 turns from the shoulder
    b.sketch(shoulder); b.circle(0, 0, 39.0); b.done()
    helix = b.helix(b.latest_sketch_name(), 9.0, THREAD_PITCH)
    b.sketch("Right")                       # sketch x = -Z: tooth at the helix start (+Z)
    # root sunk 0.5 mm into the Ø78 thread-root cylinder so the tooth overlaps the fingers
    b.poly([(-38.5, 23.92), (-41.0, 24.6), (-41.0, 25.4), (-38.5, 26.08)])
    b.done()
    print("   thread:", b.sweep(b.latest_sketch_name(), helix, cut=False))
    # the swept boss comes out as its own body; union it with the cradle before the slits
    if len(b.doc.GetBodies2(0, True) or []) > 1:
        print("  ", b.t("solidworks_combine_bodies", {"operation": "ADD"}))

    # 6 x collet slits 1.8 wide, down to 1.5 above the shoulder
    b.sketch(tip)
    w = 0.9
    for i in range(6):
        a = math.radians(i * 60.0)
        c, s = math.cos(a), math.sin(a)
        pts = [(r * c + sgn * w * s, r * s - sgn * w * c) for r, sgn in ((33.0, -1), (44.0, -1), (44.0, 1), (33.0, 1))]
        b.poly(pts)
    b.done()
    b.cut(20.5, reverse=True)

    # Live-end boss under the floor: X ±7, Z -22..-1, down to local Y 17 (= load-cell top)
    b.sketch(floor_under); b.rect(*sk_top(0, -11.5), 14.0, 21.0); b.done()
    b.extrude(5.0, reverse=True)
    # 2 x M3 clearance through boss + floor, Ø6 x 3.2 counterbores in the tumbler floor
    b.sketch(boss_bottom)
    for z in (-3.5, -18.5):
        b.circle(*sk_top(0, z), 1.7)
    b.done()
    b.cut(8.0)
    b.sketch(shoulder)
    for z in (-3.5, -18.5):
        b.circle(*sk_top(0, z), 3.0)
    b.done()
    b.cut(3.2, reverse=True)

    # 2 x internal keys (R 38.5..40.5, 3 wide, Y 8..18) running in the Part 4 keyways
    b.sketch(key_top)
    for x in (39.5, -39.5):
        b.rect(x, 0, 2.0, 3.0)
    b.done()
    b.extrude(10.0, reverse=True)

    # 18 x grip flutes along the whole skirt
    b.sketch(shoulder)
    for i in range(18):
        a = math.radians(i * 20.0)
        b.circle(43.0 * math.cos(a), 43.0 * math.sin(a), 1.0)
    b.done()
    b.cut(20.0, reverse=True)

    b.save_part(name, ["ISOMETRIC", "FRONT", "BOTTOM"], rgb=(0.92, 0.92, 0.90))


# ═══════════════════════════════════════════════════════════════════════════
# PART 1B — CLAMP COLLAR (OD 86, H 22, 15° cone, internal RH thread)
# ═══════════════════════════════════════════════════════════════════════════
def build_part1b(b: Builder):
    name = f"{PREFIX}_Part1B_ClampCollar"
    print(f"\n=== {name} ===")
    b.t("solidworks_new_part")

    b.revolve([(39.2, 0), (43.0, 0), (43.0, 22.0), (37.8, 22.0), (39.2, 16.8), (39.2, 0)], 22.0)

    # Groove helix starts at local Y 0 = cradle shoulder, same start angle/pitch/hand as the
    # cradle tooth helix, so the groove is centred on the tooth when the collar is seated.
    b.sketch("Top"); b.circle(0, 0, 39.2); b.done()
    helix = b.helix(b.latest_sketch_name(), 10.0, THREAD_PITCH)
    b.sketch("Right")
    b.poly([(-39.0, -1.15), (-41.4, -0.5), (-41.4, 0.5), (-39.0, 1.15)])
    b.done()
    print("   thread:", b.sweep(b.latest_sketch_name(), helix, cut=True))

    # 18 x grip flutes, full height
    b.sketch("Top")
    for i in range(18):
        a = math.radians(i * 20.0)
        b.circle(43.0 * math.cos(a), 43.0 * math.sin(a), 1.0)
    b.done()
    b.cut(22.0)

    b.save_part(name, ["ISOMETRIC", "FRONT"], rgb=(0.30, 0.45, 0.65))


# ═══════════════════════════════════════════════════════════════════════════
# MASTER ASSEMBLY
# ═══════════════════════════════════════════════════════════════════════════
def build_assembly(b: Builder):
    # (file, model origin X, Y, Z, mated-coaxially?)
    comps = [
        (CAD_DIR / f"{PREFIX}_Part5_Baseplate.SLDPRT", 0, 0, 0, False),
        (COTS_DIR / "COTS_WS2812B_Ring_86x72.SLDPRT", 0, Y_LED, 0, True),
        (CAD_DIR / f"{PREFIX}_Part2_DiffuserRing.SLDPRT", 0, Y_DIFF, 0, True),
        (CAD_DIR / f"{PREFIX}_Part4_MidChassis.SLDPRT", 0, Y_P4, 0, True),
        (COTS_DIR / "COTS_LoadCell_1kg.SLDPRT", 0, Y_LOADCELL, 0, False),
        (CAD_DIR / f"{PREFIX}_Part1_Cradle.SLDPRT", 0, Y_P1, 0, True),
        (CAD_DIR / f"{PREFIX}_Part1B_ClampCollar.SLDPRT", 0, Y_P1B, 0, True),
        (COTS_DIR / "COTS_LiPo_1000mAh.SLDPRT", 0, H_BASE - 6.2, -6.0, False),
        (COTS_DIR / "COTS_TP4056_Module.SLDPRT", 0, H_BASE - 6.2, 27.25, False),
        (COTS_DIR / "COTS_Qi_Receiver_Coil.SLDPRT", 0, 0.3, 0, False),
        (COTS_DIR / "COTS_ESP32_C3_SuperMini.SLDPRT", -19.0, Y_P4 + 1.0, -1.5, False),
        (COTS_DIR / "COTS_MPU6050_GY521_Box.SLDPRT", 20.5, Y_P4 + 5.0, 0, False),
        (COTS_DIR / "COTS_ERM_1027.SLDPRT", 16.0, Y_P4 + 4.0, 23.0, False),
    ]
    assemble(b, f"{PREFIX}_Master_Assembly", comps)


def assemble(b: Builder, name, comps):
    """Insert components at exact origins, mate the coaxial ones to the first component (coincident
    Front/Right + height on Top), fix the rest, check interference, save, and capture two sections."""
    print(f"\n=== {name} ===")
    b.t("solidworks_new_assembly")
    asm = b.doc

    def insert(path, x, y, z):
        before = {c.Name2 for c in (asm.GetComponents(True) or [])}
        b.t("solidworks_insert_component", {"path": str(path), "x": x, "y": y, "z": z})
        comp = next(c for c in asm.GetComponents(True) if c.Name2 not in before)
        o = comp.Transform2.ArrayData
        return comp, (o[9] * 1000.0, o[10] * 1000.0, o[11] * 1000.0)

    # AddComponent5 places the component's bounding-box centre (not its origin) at (x, y, z),
    # so insert once, measure where the origin landed, and re-insert shifted by the error.
    null_data = win32com.client.VARIANT(pythoncom.VT_DISPATCH, None)
    placed = []
    for path, x, y, z, coax in comps:
        if not path.exists():
            print(f"   [!] missing {path.name}, skipped")
            continue
        comp, (ox, oy, oz) = insert(path, x, y, z)
        if max(abs(ox - x), abs(oy - y), abs(oz - z)) > 0.001:
            asm.ClearSelection2(True)
            comp.Select4(False, null_data, False)
            P(asm, "EditDelete")
            comp, (ox, oy, oz) = insert(path, 2 * x - ox, 2 * y - oy, 2 * z - oz)
        placed.append((comp.Name2, path.stem, x, y, z, coax))
    P(asm, "EditRebuild3")

    # Exact origin placement first, then coaxial + height mates for the revolved stack.
    base = placed[0][0]
    for cname, stem, x, y, z, coax in placed[1:]:
        if coax:
            for pl in ("Front", "Right"):
                b.t("solidworks_add_mate", {"mateType": "COINCIDENT",
                                            "entity1": {"plane": pl, "component": base},
                                            "entity2": {"plane": pl, "component": cname}})
            height = ({"mateType": "DISTANCE", "distance": y} if abs(y) > 1e-6
                      else {"mateType": "COINCIDENT"})
            b.t("solidworks_add_mate", {**height,
                                        "entity1": {"plane": "Top", "component": base},
                                        "entity2": {"plane": "Top", "component": cname}})
    # The baseplate and everything that is not mated are fixed where they were placed.
    by_name = {c.Name2: c for c in asm.GetComponents(True)}
    for cname, stem, x, y, z, coax in placed:
        if not coax and not P(by_name[cname], "IsFixed"):
            asm.ClearSelection2(True)
            by_name[cname].Select4(False, null_data, False)
            P(asm, "FixComponent")
    asm.ClearSelection2(True)
    asm.ForceRebuild3(True)

    print("\n   Component origins after solve (mm):")
    for c in asm.GetComponents(True):
        arr = c.Transform2.ArrayData
        print(f"      {c.Name2:45s} X={arr[9]*1000:7.2f}  Y={arr[10]*1000:7.2f}  Z={arr[11]*1000:7.2f}")

    print("\n   Interference check:")
    print("   ", b.t("solidworks_check_interference"))

    target = CAD_DIR / f"{name}.SLDASM"
    step = b.exports / f"{name}.STEP"
    for p in (target, step):
        if p.exists():
            p.unlink()
    b.hide_reference_geometry()
    b.t("solidworks_save_document", {"path": str(target)})
    b.t("solidworks_save_document", {"path": str(step)})
    b.capture(["ISOMETRIC", "FRONT", "TOP"], name.replace(".", ""))

    # Section A (XY plane, remove Z > 0) and section B (YZ plane, remove X > 0); not saved.
    for label, cx, cy, w, h, view in (("SectionXY", 0, -50, 140, 100, "FRONT"),
                                      ("SectionYZ", 50, 0, 100, 140, "RIGHT")):
        b.sketch("Top"); b.rect(cx, cy, w, h); b.done()
        cut_name = b.cut(100.0, reverse=True)
        b.hide_reference_geometry()
        b.capture([view, "ISOMETRIC"], f"{name.replace('.', '')}_{label}")
        asm.ClearSelection2(True)
        asm.FeatureByName(cut_name).Select2(False, 0)
        P(asm, "EditDelete")
    b.app.CloseDoc(P(asm, "GetTitle"))
    print(f"   [DONE] {target.name}")


STEPS = {"cots": build_cots, "part5": build_part5, "part2": build_part2, "part4": build_part4,
         "part1": build_part1, "part1b": build_part1b, "asm": build_assembly}


def main():
    wanted = [a.lower() for a in sys.argv[1:]] or list(STEPS)
    server = SolidWorksMCPServer()
    if not server.connection.connect():
        sys.exit("[!] SolidWorks connection failed")
    server.connection.app.Visible = True
    server.connection.app.CloseAllDocuments(True)
    b = Builder(server)
    for step in wanted:
        STEPS[step](b)
    print("\nOutputs: mechanical/cad_models (SLDPRT/SLDASM), exports/v3 (STEP/STL), exports/v3/inspection (PNG)")


if __name__ == "__main__":
    main()
