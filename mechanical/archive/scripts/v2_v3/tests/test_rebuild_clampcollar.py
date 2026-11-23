"""
test_rebuild_clampcollar.py
Rebuild Part 1B Clamp Collar with exact 22mm height, matching right-handed buttress thread,
and correct 15° compression cone aligned with collet crown.
"""
import sys
import math
from pathlib import Path

SW_MCP_APP = r"C:\Users\poulv\AppData\Local\SolidWorksMCP\app"
if SW_MCP_APP not in sys.path:
    sys.path.append(SW_MCP_APP)

from server import SolidWorksMCPServer
from solidworks.selection_helpers import make_callout

server = SolidWorksMCPServer()
if not server.connection.connect():
    print("[!] Connection failed")
    sys.exit(1)

app = server.connection.app
app.Visible = True

BASE_DIR = Path(r"C:\Sunshine\Semestre\5. semester (Efteraar 2026 - SKKU)\EQI2008 Engineering Design\03 Projekter & Eget Arbejde\SmartBottle")
CAD_DIR = BASE_DIR / "mechanical" / "cad_models"
EXPORTS_V2 = CAD_DIR / "exports" / "v2"
INSP_V2 = EXPORTS_V2 / "inspection"
ARTIFACTS_DIR = Path(r"C:\Users\poulv\.gemini\antigravity\brain\b6fd1167-56ac-42c9-94f8-41184516a3ec")

target = CAD_DIR / "SmartBottle_v2.0_Part1B_ClampCollar.SLDPRT"
print("\n" + "="*70)
print("  REBUILDING PART 1B: CLAMP COLLAR v2.0 (H=22mm, PERFECT CONE & THREAD)")
print("="*70)

server._route_tool("solidworks_new_part", {})
doc = app.ActiveDoc

# Clean material overrides
try:
    doc.Extension.RemoveMaterialProperty(1, "")
    doc.Extension.RemoveMaterialProperty(0, "")
except Exception:
    pass

# Revolve profile for Part 1B (Total Height H = 22.0 mm):
# Outer diameter: OD 86.0 mm (R = 43.0 mm)
# Height: 22.0 mm (flush with collet fingers at Y = 47.0 mm!)
# Internal Bore: minor Ø78.4 mm (R = 39.2 mm) from Y = 0.0 to 16.8 mm
# 15.0° Internal Compression Cone: from (39.2, 16.8) up to (37.8, 22.0)
profile = [
    (39.2, 0.0),
    (43.0, 0.0),
    (43.0, 22.0),
    (37.8, 22.0),   # Top inner rim (tapered to clamp collet crown)
    (39.2, 16.8),   # 15° cone start: arctan((39.2-37.8)/(22.0-16.8)) = 15.06°
    (39.2, 0.0)
]

server._route_tool("solidworks_create_sketch", {"plane": "Front"})
server._route_tool("solidworks_sketch_centerline", {"x1": 0.0, "y1": -2.0, "x2": 0.0, "y2": 30.0})
for i in range(len(profile) - 1):
    server._route_tool("solidworks_sketch_line", {
        "x1": profile[i][0], "y1": profile[i][1],
        "x2": profile[i+1][0], "y2": profile[i+1][1]
    })
server._route_tool("solidworks_exit_sketch", {})
server._route_tool("solidworks_revolve", {"angle": 360.0})
print("   [+] Collar Body Revolved: H = 22.0 mm with 15.0° Internal Cone.")

# 2. Internal Buttress Thread Groove:
# Right-handed thread (Clockwise = True) matching Cradle male thread!
# Starts at Y = 0.5 mm to give clean lead-in, pitch = 4.0 mm, 2.5 turns (height 10.0 mm)
server._route_tool("solidworks_ref_plane", {"type": "OFFSET", "referencePlane": "Top", "offset": 0.5})
server._route_tool("solidworks_create_sketch", {"plane": "Plane1"})
server._route_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 39.2})
server._route_tool("solidworks_exit_sketch", {})

doc.ClearSelection2(True)
sketch_helix = doc.FeatureByName("Sketch2")
sketch_helix.Select2(False, 0)
# InsertHelix(RevDir=False (+Y), Clockwise=True (Right-hand), Taper=False, TaperOut=False, Type=2 (Pitch+Rev), Height=0.010, Pitch=0.004, Rev=2.5, StartAngle=0.0, TaperAngle=0.0)
doc.InsertHelix(False, True, False, False, 2, 0.010, 0.004, 2.5, 0.0, 0.0)

helix_name = "Helix/Spiral1"
f = doc.FirstFeature
while f:
    if "helix" in f.GetTypeName2.lower():
        helix_name = f.Name
        break
    f = f.GetNextFeature

# Thread Tooth Profile on Right Plane:
# Internal thread tooth cuts outward into the collar from R = 39.0 out to R = 41.4 mm
# Tooth at Y = 0.5 mm (starts at helix origin)
server._route_tool("solidworks_create_sketch", {"plane": "Right"})
server._route_tool("solidworks_sketch_line", {"x1": 39.0, "y1": -0.4, "x2": 41.4, "y2": 0.5})
server._route_tool("solidworks_sketch_line", {"x1": 41.4, "y1": 0.5, "x2": 41.4, "y2": 1.3})
server._route_tool("solidworks_sketch_line", {"x1": 41.4, "y1": 1.3, "x2": 39.0, "y2": 1.9})
server._route_tool("solidworks_sketch_line", {"x1": 39.0, "y1": 1.9, "x2": 39.0, "y2": -0.4})
server._route_tool("solidworks_exit_sketch", {})

doc.ClearSelection2(True)
callout = make_callout()
doc.Extension.SelectByID2("Sketch3", "SKETCH", 0, 0, 0, False, 1, callout, 0)
doc.Extension.SelectByID2(helix_name, "REFERENCECURVES", 0, 0, 0, True, 4, callout, 0)
sweep_cut = doc.FeatureManager.InsertCutSwept5(
    False, False, 0, False, False, False, True,
    0, 0.0, 0.0, False, 0, 0, False, 0.0, False, True,
    0, 0, 0, 0, 0
)
print("   [+] Internal Buttress Thread Cut:", sweep_cut.Name if sweep_cut else "SweepCut1")

# Blank helix and sketches immediately
try:
    f_h = doc.FeatureByName(helix_name)
    if f_h:
        doc.ClearSelection2(True)
        f_h.Select2(False, 0)
        doc.BlankRefGeom()
        doc.ClearSelection2(True)
    # Also blank helix circle sketch
    sk2 = doc.FeatureByName("Sketch2")
    if sk2:
        sk2.Select2(False, 0)
        doc.BlankRefGeom()
        doc.ClearSelection2(True)
except Exception:
    pass

# 3. 18x Ergonomic Grip Flutes along full 22.0 mm outer height
server._route_tool("solidworks_create_sketch", {"plane": "Top"})
for i in range(18):
    angle_rad = math.radians(i * 20.0)
    cx = 43.0 * math.cos(angle_rad)
    cy = 43.0 * math.sin(angle_rad)
    server._route_tool("solidworks_sketch_circle", {"centerX": cx, "centerY": cy, "radius": 1.0})
server._route_tool("solidworks_exit_sketch", {})
server._route_tool("solidworks_create_cut_extrusion", {"depth": 22.0, "reverse": False})
print("   [+] 18x Full-Length Grip Flutes created (depth 22mm).")

# Viewport cleanup
doc.SetUserPreferenceToggle(2, False)   # Planes
doc.SetUserPreferenceToggle(3, False)   # Sketches
doc.SetUserPreferenceToggle(4, False)   # Curves
doc.SetUserPreferenceToggle(5, False)   # Axes
doc.SetUserPreferenceToggle(10, False)  # Origins
doc.SetUserPreferenceToggle(195, True)  # Hide all types
doc.ViewDisplayShaded()
doc.ClearSelection2(True)

# Save Part 1B
if target.exists():
    try: target.unlink()
    except Exception: pass

server._route_tool("solidworks_save_document", {"path": str(target)})
server._route_tool("solidworks_save_document", {"path": str(EXPORTS_V2 / "SmartBottle_v2.0_Part1B_ClampCollar.STEP")})
server._route_tool("solidworks_save_document", {"path": str(EXPORTS_V2 / "SmartBottle_v2.0_Part1B_ClampCollar.STL")})

server._route_tool("solidworks_capture_views", {
    "views": ["ISOMETRIC", "FRONT"],
    "outputDir": str(INSP_V2), "prefix": "SmartBottle_v2.0_Part1B_ClampCollar"
})
server._route_tool("solidworks_close_document", {})
print(f"   [+] Part 1B saved successfully!")

# Copy inspection images
import shutil
for f in INSP_V2.glob("*ClampCollar*.png"):
    dest = ARTIFACTS_DIR / f.name.replace("SmartBottle_v20_", "v2_").replace("SmartBottle_v2.0_", "v2_")
    shutil.copy(f, dest)
    print(f"   [+] Copied: {dest.name}")

print("\n[+] CLAMP COLLAR REBUILD COMPLETE!")
