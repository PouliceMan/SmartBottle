import sys
import os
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

print("\n[*] Opening Master Assembly to capture close-up section view...")
server._route_tool("solidworks_open_document", {"path": str(asm_target)})
doc = server.connection.app.ActiveDoc

# Suppress / hide Tumbler for a crystal clear view of the collar and fingers
model_doc = doc
comp_enum = model_doc.GetComponents(False)
for comp in comp_enum:
    if "tumbler" in comp.Name2.lower():
        comp.SetSuppression2(0) # 0 = swComponentSuppressed
        print(f"   [+] Suppressed {comp.Name2} for clear locking view")

# Create cross-section cut:
server._route_tool("solidworks_create_sketch", {"plane": "Top"})
server._route_tool("solidworks_sketch_rectangle", {"width": 120.0, "height": 80.0, "centerX": 0.0, "centerY": -40.0})
server._route_tool("solidworks_exit_sketch", {})

cut_res = server._route_tool("solidworks_create_cut_extrusion", {
    "depth": 50.0,
    "reverse": True
})
print("   [+] Section cut created.")

# Look at Front view and zoom to fit
server._route_tool("solidworks_look_at_model", {"view": "FRONT", "zoomToFit": True})
front_img = INSPECTION_DIR / "SmartBottle_Locking_Section_CloseUp_front.png"
server._route_tool("solidworks_save_document", {"path": str(front_img)})

server._route_tool("solidworks_look_at_model", {"view": "ISOMETRIC", "zoomToFit": True})
iso_img = INSPECTION_DIR / "SmartBottle_Locking_Section_CloseUp_isometric.png"
server._route_tool("solidworks_save_document", {"path": str(iso_img)})

# Close without saving
app = server.connection.app
title = doc.GetTitle() if callable(doc.GetTitle) else doc.GetTitle
app.QuitDoc(str(title))
try:
    app.ExitApp()
except Exception:
    pass

print("[+] Close-up renders captured!")
