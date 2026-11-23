import sys
import os
import json
import time
from pathlib import Path

# Force UTF-8
sys.stdout.reconfigure(encoding='utf-8')

SW_MCP_APP = r"C:\Users\poulv\AppData\Local\SolidWorksMCP\app"
if SW_MCP_APP not in sys.path:
    sys.path.append(SW_MCP_APP)

from server import SolidWorksMCPServer

CAD_MODELS_DIR = Path(r"C:\Sunshine\Semestre\5. semester (Efteraar 2026 - SKKU)\EQI2008 Engineering Design\03 Projekter & Eget Arbejde\SmartBottle\mechanical\cad_models")
COTS_DIR = CAD_MODELS_DIR / "cots"

server = SolidWorksMCPServer()
if not server.connection.connect():
    print("[!] Could not connect to SolidWorks.")
    sys.exit(1)

print("[+] Connected to SolidWorks successfully.")

files_to_import = [
    ("COTS_MPU6050_IMU.STEP", "COTS_MPU6050_IMU.SLDPRT"),
    ("COTS_StrainGage_LoadCell.stp", "COTS_StrainGage_LoadCell.SLDPRT"),
    ("COTS_Tactile_Button.STEP", "COTS_Tactile_Button.SLDPRT"),
    ("TP4056_USB_C_Board.STEP", "COTS_TP4056_Module_Real.SLDPRT"),
    ("ESP32_C3_MINI_1.STEP", "COTS_ESP32_C3_MINI_1.SLDPRT")
]

for src_name, dst_name in files_to_import:
    src_path = COTS_DIR / src_name
    dst_path = COTS_DIR / dst_name
    if not src_path.exists():
        print(f"[-] Missing source: {src_path.name}")
        continue
    
    print(f"\n[*] Importing: {src_name}...")
    t0 = time.time()
    try:
        res = server._route_tool("solidworks_import_file", {
            "path": str(src_path),
            "linked": False,
            "recognizeFeatures": False
        })
        print(f"    Import result ({time.time()-t0:.2f}s): {res}")
        
        # Save as native SLDPRT
        save_res = server._route_tool("solidworks_save_document", {"path": str(dst_path)})
        print(f"    Save result: {save_res}")
        
        # Mass / Bounding properties
        mass_res = server._route_tool("solidworks_get_mass_properties", {})
        print(f"    Mass properties: {mass_res}")
        
        # Close document
        server._route_tool("solidworks_close_document", {})
    except Exception as e:
        print(f"[!] Error processing {src_name}: {e}")

print("\n[*] All COTS imports completed!")
