"""
scratch_fix_visuals.py
Test removing corrupt material properties and testing the exact cut orientation.
"""
import sys
from pathlib import Path

SW_MCP_APP = r"C:\Users\poulv\AppData\Local\SolidWorksMCP\app"
if SW_MCP_APP not in sys.path:
    sys.path.append(SW_MCP_APP)

from server import SolidWorksMCPServer

server = SolidWorksMCPServer()
server.connection.connect()
app = server.connection.app
app.Visible = True

BASE_DIR = Path(r"C:\Sunshine\Semestre\5. semester (Efteraar 2026 - SKKU)\EQI2008 Engineering Design\03 Projekter & Eget Arbejde\SmartBottle")
CAD_DIR = BASE_DIR / "mechanical" / "cad_models"
ARTIFACTS_DIR = Path(r"C:\Users\poulv\.gemini\antigravity\brain\b6fd1167-56ac-42c9-94f8-41184516a3ec")

# 1. Clean materials from all parts
parts = [
    "SmartBottle_v2.0_Part5_Baseplate.SLDPRT",
    "SmartBottle_v2.0_Part2_DiffuserRing.SLDPRT",
    "SmartBottle_v2.0_Part4_MidChassis.SLDPRT",
    "SmartBottle_v2.0_Part1_Cradle.SLDPRT",
    "SmartBottle_v2.0_Part1B_ClampCollar.SLDPRT"
]

for p_name in parts:
    p_path = CAD_DIR / p_name
    server._route_tool("solidworks_open_document", {"path": str(p_path)})
    doc = app.ActiveDoc
    try:
        doc.Extension.RemoveMaterialProperty(1, "")
        doc.Extension.RemoveMaterialProperty(0, "")
    except Exception as e:
        print("RemoveMat err:", e)
    # Blank helix
    f = doc.FirstFeature
    while f:
        t = f.GetTypeName2.lower()
        if "helix" in t or "spiral" in t:
            f.Select2(False, 0)
            doc.BlankRefGeom()
        f = f.GetNextFeature
    doc.ClearSelection2(True)
    doc.Save()
    app.QuitDoc(doc.GetTitle)
    print(f"[+] Cleaned material and saved: {p_name}")

# 2. Open Assembly, verify opaque view
asm_path = CAD_DIR / "SmartBottle_v2.0_Master_Assembly.SLDASM"
server._route_tool("solidworks_open_document", {"path": str(asm_path)})
doc = app.ActiveDoc

# Clean assembly materials & viewport
try:
    doc.Extension.RemoveMaterialProperty(1, "")
    doc.Extension.RemoveMaterialProperty(0, "")
except Exception:
    pass

comps = doc.GetComponents(False)
for c in comps:
    try:
        c.RemoveMaterialProperty2(1, "")
        c.RemoveMaterialProperty2(0, "")
    except Exception:
        pass

doc.SetUserPreferenceToggle(2, False)   # Planes
doc.SetUserPreferenceToggle(3, False)   # Sketches
doc.SetUserPreferenceToggle(4, False)   # Curves
doc.SetUserPreferenceToggle(5, False)   # Axes
doc.SetUserPreferenceToggle(10, False)  # Origins
doc.SetUserPreferenceToggle(195, True)  # Hide all types
doc.ViewDisplayShaded()

# Capture Full Master Assembly Isometric (Opaque)
doc.ShowNamedView2("", 7) # Isometric
doc.ViewZoomtofit2()
full_iso = ARTIFACTS_DIR / "v2_Master_Assembly_isometric.png"
doc.SaveAs3(str(full_iso), 0, 2)
print("Saved full opaque assembly:", full_iso)

# Now test cut: cut the FRONT half so Front view looks inside!
# Top plane normal is +Y.
# We want to remove Y >= 0 to 90mm, and Z from 0 to +60mm (the FRONT half).
# In Top plane sketch, let's see which Y direction is +Z:
server._route_tool("solidworks_create_sketch", {"plane": "Top"})
server._route_tool("solidworks_sketch_rectangle", {"width": 120.0, "height": 80.0, "centerX": 0.0, "centerY": 40.0})
server._route_tool("solidworks_exit_sketch", {})
server._route_tool("solidworks_create_cut_extrusion", {"depth": 90.0, "reverse": False})

doc.ClearSelection2(True)
doc.SetUserPreferenceToggle(195, True)
doc.ViewDisplayShaded()

# Front section view
doc.ShowNamedView2("", 1) # Front
doc.ViewZoomtofit2()
sec_front = ARTIFACTS_DIR / "v2_Section_CloseUp_front.png"
doc.SaveAs3(str(sec_front), 0, 2)
print("Saved section front:", sec_front)

# Isometric section view
doc.ShowNamedView2("", 7) # Isometric
doc.ViewZoomtofit2()
sec_iso = ARTIFACTS_DIR / "v2_Section_CloseUp_isometric.png"
doc.SaveAs3(str(sec_iso), 0, 2)
print("Saved section iso:", sec_iso)

app.QuitDoc(doc.GetTitle)
print("DONE!")
