import sys
import os
import json
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')

SW_MCP_APP = r"C:\Users\poulv\AppData\Local\SolidWorksMCP\app"
if SW_MCP_APP not in sys.path:
    sys.path.append(SW_MCP_APP)

from server import SolidWorksMCPServer

CAD_MODELS_DIR = Path(r"C:\Sunshine\Semestre\5. semester (Efteraar 2026 - SKKU)\EQI2008 Engineering Design\03 Projekter & Eget Arbejde\SmartBottle\mechanical\cad_models")
COTS_DIR = CAD_MODELS_DIR / "cots"

server = SolidWorksMCPServer()
if not server.connection.connect():
    print("[!] Failed to connect to SolidWorks.")
    sys.exit(1)

parts_to_inspect = [
    COTS_DIR / "COTS_TP4056_Module_Real.SLDPRT",
    COTS_DIR / "COTS_MPU6050_IMU.SLDPRT",
    COTS_DIR / "COTS_Tactile_Button.SLDPRT",
    COTS_DIR / "COTS_LoadCell_1kg.SLDPRT"
]

for p in parts_to_inspect:
    if not p.exists():
        print(f"[-] Missing: {p.name}")
        continue
    print(f"\n=== Inspecting {p.name} ===")
    server._route_tool("solidworks_open_document", {"path": str(p)})
    mass = server._route_tool("solidworks_get_mass_properties", {})
    print(f"   Mass: {mass}")
    
    # Let's get part box using COM doc
    doc = server.connection.get_active_doc()
    box = doc.GetPartBox(True)
    if box:
        dx = (box[3] - box[0]) * 1000.0
        dy = (box[4] - box[1]) * 1000.0
        dz = (box[5] - box[2]) * 1000.0
        print(f"   Dimensions (dx, dy, dz): {dx:.2f} x {dy:.2f} x {dz:.2f} mm")
        print(f"   X: [{box[0]*1000:.2f}, {box[3]*1000:.2f}] mm")
        print(f"   Y: [{box[1]*1000:.2f}, {box[4]*1000:.2f}] mm")
        print(f"   Z: [{box[2]*1000:.2f}, {box[5]*1000:.2f}] mm")
    
    server._route_tool("solidworks_close_document", {})

# Close any open documents
server.connection.app.CloseAllDocuments(True)
print("\n[+] Inspection done!")
