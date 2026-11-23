import sys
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
asm_path = CAD_MODELS_DIR / "SmartBottle_Master_Assembly.SLDASM"

print("[*] Updating Master Assembly with real helical components...")
server._route_tool("solidworks_open_document", {"path": str(asm_path)})
app = server.connection.app
doc = app.ActiveDoc
doc.ForceRebuild3(True)

# Capture clean assembly views
server._route_tool("solidworks_capture_views", {
    "views": ["ISOMETRIC", "FRONT", "TOP"],
    "outputDir": str(INSPECTION_DIR),
    "prefix": "SmartBottle_Full_Assembly"
})

# Save assembly
server._route_tool("solidworks_save_document", {"path": str(asm_path)})

# Create cross section cut in +Y direction
server._route_tool("solidworks_create_sketch", {"plane": "Top"})
server._route_tool("solidworks_sketch_rectangle", {"width": 120.0, "height": 80.0, "centerX": 0.0, "centerY": -40.0})
server._route_tool("solidworks_exit_sketch", {})
server._route_tool("solidworks_create_cut_extrusion", {
    "depth": 260.0,
    "endCondition": "THROUGH_ALL",
    "reverse": True
})

server._route_tool("solidworks_capture_views", {
    "views": ["ISOMETRIC", "FRONT"],
    "outputDir": str(INSPECTION_DIR),
    "prefix": "SmartBottle_Full_Assembly_Section"
})

# Close without saving cut
doc_title = doc.GetTitle() if callable(doc.GetTitle) else doc.GetTitle
app.QuitDoc(str(doc_title))
app.ExitApp()
print("[+] Master assembly updated and rendered with real helical thread!")
