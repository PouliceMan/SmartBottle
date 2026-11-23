import sys
import os
import json
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')

SW_MCP_APP = r"C:\Users\poulv\AppData\Local\SolidWorksMCP\app"
if SW_MCP_APP not in sys.path:
    sys.path.append(SW_MCP_APP)

from server import SolidWorksMCPServer

server = SolidWorksMCPServer()
if not server.connection.connect():
    print("[!] Failed to connect to SolidWorks.")
    sys.exit(1)

CAD_MODELS_DIR = Path(r"C:\Sunshine\Semestre\5. semester (Efteraar 2026 - SKKU)\EQI2008 Engineering Design\03 Projekter & Eget Arbejde\SmartBottle\mechanical\cad_models")
INSPECTION_DIR = CAD_MODELS_DIR / "exports" / "inspection"
asm_target = CAD_MODELS_DIR / "SmartBottle_Master_Assembly.SLDASM"

print("\n[*] Opening Master Assembly to capture true cross-section view...")
server._route_tool("solidworks_open_document", {"path": str(asm_target)})

# Create cross-section cut:
# Top plane is at Y=0. Model extends from Y=0 to Y=246.9 mm.
# Sketch on Top plane: cover Z from 0 to +60 mm (sketch Y from 0 to -60 mm)
server._route_tool("solidworks_create_sketch", {"plane": "Top"})
server._route_tool("solidworks_sketch_rectangle", {"width": 120.0, "height": 80.0, "centerX": 0.0, "centerY": -40.0})
server._route_tool("solidworks_exit_sketch", {})

# Cut upwards in +Y direction with reverse=True:
cut_res = server._route_tool("solidworks_create_cut_extrusion", {
    "depth": 260.0,
    "endCondition": "THROUGH_ALL",
    "reverse": True
})
print("   [+] Section Cut result:", cut_res)

# Capture section views
server._route_tool("solidworks_capture_views", {
    "views": ["ISOMETRIC", "FRONT", "RIGHT"],
    "outputDir": str(INSPECTION_DIR),
    "prefix": "SmartBottle_Full_Assembly_Section"
})
print("   [+] Captured true section views!")

# Close without saving cut feature so master assembly remains pristine
app = server.connection.app
doc = app.ActiveDoc
title = doc.GetTitle() if callable(doc.GetTitle) else doc.GetTitle
app.QuitDoc(str(title))
app.ExitApp()
print("[+] Finished and closed cleanly.")
