import sys
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')

SW_MCP_APP = r"C:\Users\poulv\AppData\Local\SolidWorksMCP\app"
if SW_MCP_APP not in sys.path:
    sys.path.append(SW_MCP_APP)

from server import SolidWorksMCPServer
from solidworks.selection_helpers import make_callout

server = SolidWorksMCPServer()
if not server.connection.connect():
    sys.exit(1)

CAD_MODELS_DIR = Path(r"C:\Sunshine\Semestre\5. semester (Efteraar 2026 - SKKU)\EQI2008 Engineering Design\03 Projekter & Eget Arbejde\SmartBottle\mechanical\cad_models")
app = server.connection.app
server._route_tool("solidworks_new_part", {})
doc = app.ActiveDoc

# 1. Base Cylinder: OD 80mm x 20mm
server._route_tool("solidworks_create_sketch", {"plane": "Top"})
server._route_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 40.0})
server._route_tool("solidworks_exit_sketch", {})
server._route_tool("solidworks_create_extrusion", {"depth": 20.0, "reverse": False})

# 2. Circle sketch for helix
server._route_tool("solidworks_create_sketch", {"plane": "Top"})
server._route_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 40.0})
server._route_tool("solidworks_exit_sketch", {})

doc.ClearSelection2(True)
sketch_feat = doc.FeatureByName("Sketch2")
sketch_feat.Select2(False, 0)

# Call doc.InsertHelix:
print("[*] Calling doc.InsertHelix...")
doc.InsertHelix(
    False,       # Reversed
    True,        # Clockwised
    False,       # Tapered
    False,       # Outward
    2,           # Helixdef (Height and Pitch)
    0.012,       # Height (12mm)
    0.004,       # Pitch (4mm)
    3.0,         # Revolution (3 turns)
    0.0,         # TaperAngle
    0.0          # Startangle (0 rad, aligned with Right plane at X=40, Z=0)
)
print("   [+] Helix created!")

# Find helix feature name
helix_name = "Helix/Spiral1"
feat = doc.FirstFeature
while feat:
    if "helix" in feat.GetTypeName2.lower():
        helix_name = feat.Name
        break
    feat = feat.GetNextFeature
print(f"   [+] Helix feature name: {helix_name}")

# 3. Create thread cross-section profile on Right plane:
# At X = 40.0 mm on cylinder face
print("[*] Creating thread cross-section profile on Right plane...")
server._route_tool("solidworks_create_sketch", {"plane": "Right"})
# Trapezoidal thread profile:
# Base at X = 40.0mm (slightly inside cylinder at 39.8mm for robust solid merge)
server._route_tool("solidworks_sketch_line", {"x1": 39.8, "y1": 1.0, "x2": 41.4, "y2": 1.5})
server._route_tool("solidworks_sketch_line", {"x1": 41.4, "y1": 1.5, "x2": 41.4, "y2": 2.5})
server._route_tool("solidworks_sketch_line", {"x1": 41.4, "y1": 2.5, "x2": 39.8, "y2": 3.0})
server._route_tool("solidworks_sketch_line", {"x1": 39.8, "y1": 3.0, "x2": 39.8, "y2": 1.0})
server._route_tool("solidworks_exit_sketch", {})

# 4. Sweep profile along helix!
print("[*] Sweeping profile along helix...")
doc.ClearSelection2(True)
callout = make_callout()
prof_ok = doc.Extension.SelectByID2("Sketch3", "SKETCH", 0, 0, 0, False, 1, callout, 0)
helix_ok = doc.Extension.SelectByID2(helix_name, "REFERENCECURVES", 0, 0, 0, True, 4, callout, 0)
print(f"   Selection: profile={prof_ok}, helix={helix_ok}")

sweep_feat = doc.FeatureManager.InsertProtrusionSwept4(
    False,      # Propagate
    False,      # Alignment
    0,          # TwistCtrlOption: 0 = none
    False,      # PathAlign
    False,      # KeepTangency
    0,          # ThinType
    0.0,        # ThinThickness1
    0.0,        # ThinThickness2
    False,      # ThinReverse
    True,       # Merge
    True,       # UseFeatScope
    True,       # UseAutoSelect
    0,          # StartTangentType
    0,          # EndTangentType
    False,      # IsThinBody
    0.0,        # TwistAngle
    False,      # MergeSmoothFaces
    0, 0, 0     # trailing SW2025 params
)
print("   [+] Sweep result feature:", sweep_feat.Name if sweep_feat else None)

# Save inspection render
target = CAD_MODELS_DIR / "exports" / "inspection" / "Test_Real_Helix_Thread"
server._route_tool("solidworks_capture_views", {
    "views": ["ISOMETRIC", "FRONT"],
    "outputDir": str(CAD_MODELS_DIR / "exports" / "inspection"),
    "prefix": "Test_Real_Helix_Thread"
})

# Close doc
doc_title = doc.GetTitle() if callable(doc.GetTitle) else doc.GetTitle
app.QuitDoc(str(doc_title))
app.ExitApp()
