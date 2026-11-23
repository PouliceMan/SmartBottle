import sys
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')

SW_MCP_APP = r"C:\Users\poulv\AppData\Local\SolidWorksMCP\app"
if SW_MCP_APP not in sys.path:
    sys.path.append(SW_MCP_APP)

from server import SolidWorksMCPServer

server = SolidWorksMCPServer()
server.connection.connect()

CAD_MODELS_DIR = Path(r"C:\Sunshine\Semestre\5. semester (Efteraar 2026 - SKKU)\EQI2008 Engineering Design\03 Projekter & Eget Arbejde\SmartBottle\mechanical\cad_models")
INSPECTION_DIR = CAD_MODELS_DIR / "exports" / "inspection"
asm_target = CAD_MODELS_DIR / "SmartBottle_Master_Assembly.SLDASM"

server._route_tool("solidworks_open_document", {"path": str(asm_target)})
doc = server.connection.app.ActiveDoc

# Suppress tumbler
for comp in doc.GetComponents(False):
    if "tumbler" in comp.Name2.lower():
        comp.SetSuppression2(0)

# Create section cut
server._route_tool("solidworks_create_sketch", {"plane": "Top"})
server._route_tool("solidworks_sketch_rectangle", {"width": 120.0, "height": 80.0, "centerX": 0.0, "centerY": -40.0})
server._route_tool("solidworks_exit_sketch", {})
server._route_tool("solidworks_create_cut_extrusion", {"depth": 60.0, "reverse": True})

# Capture png views
server._route_tool("solidworks_capture_views", {
    "views": ["FRONT", "ISOMETRIC", "RIGHT"],
    "outputDir": str(INSPECTION_DIR),
    "prefix": "SmartBottle_Locking_Section_CloseUp"
})

app = server.connection.app
title = doc.GetTitle() if callable(doc.GetTitle) else doc.GetTitle
app.QuitDoc(str(title))
print("[+] Close-up PNG views captured!")
