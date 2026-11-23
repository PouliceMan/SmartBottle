"""
test_crisp_render.py
Test rendering with standard bright appearance and curves hidden.
"""
import sys
from pathlib import Path
import win32com.client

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

# Open Part 1 Cradle
p1 = CAD_DIR / "SmartBottle_v2.0_Part1_Cradle.SLDPRT"
server._route_tool("solidworks_open_document", {"path": str(p1)})
doc = app.ActiveDoc

# Remove any custom material property overrides:
try:
    doc.Extension.RemoveMaterialProperty(1, "")
    doc.Extension.RemoveMaterialProperty(0, "")
except Exception as e:
    print("Remove mat prop:", e)

# Explicitly hide Helix/Spiral1 feature
f_helix = doc.FeatureByName("Helix/Spiral1")
if f_helix:
    doc.ClearSelection2(True)
    f_helix.Select2(False, 0)
    doc.BlankRefGeom()

# Hide all types + curves
doc.SetUserPreferenceToggle(2, False)   # Planes
doc.SetUserPreferenceToggle(3, False)   # Sketches
doc.SetUserPreferenceToggle(4, False)   # Curves (Helix)
doc.SetUserPreferenceToggle(5, False)   # Axes
doc.SetUserPreferenceToggle(10, False)  # Origins
doc.SetUserPreferenceToggle(195, True)  # Hide all types

# Shaded with edges mode
doc.ViewDisplayShaded()

# Fit and capture
doc.ShowNamedView2("", 7) # Isometric
doc.ViewZoomtofit2()

test_png = ARTIFACTS_DIR / "test_cradle_crisp.png"
doc.SaveAs3(str(test_png), 0, 2)
print("Saved:", test_png)
app.QuitDoc(str(doc.GetTitle))
