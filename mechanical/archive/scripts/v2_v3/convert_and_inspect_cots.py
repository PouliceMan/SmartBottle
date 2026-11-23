import sys
import os
import json
import time
from pathlib import Path
import win32com.client

sys.stdout.reconfigure(encoding='utf-8')

CAD_DIR = Path(r"C:\Sunshine\Semestre\5. semester (Efteraar 2026 - SKKU)\EQI2008 Engineering Design\03 Projekter & Eget Arbejde\SmartBottle\mechanical\cad_models")
COTS_DIR = CAD_DIR / "cots"

# Connect to running SolidWorks
print("[*] Connecting to SolidWorks COM...")
try:
    app = win32com.client.GetActiveObject("SldWorks.Application")
    print(f"[+] Connected to running SolidWorks: {app.RevisionNumber}")
except Exception:
    print("[*] Starting SolidWorks instance...")
    app = win32com.client.Dispatch("SldWorks.Application")
    app.Visible = True
    print(f"[+] Started SolidWorks: {app.RevisionNumber}")

step_files = [
    COTS_DIR / "TP4056_USB_C_Board.STEP",
    COTS_DIR / "COTS_MPU6050_IMU.STEP",
    COTS_DIR / "COTS_StrainGage_LoadCell.stp",
    COTS_DIR / "COTS_Tactile_Button.STEP",
    COTS_DIR / "ESP32_C3_MINI_1.STEP"
]

swDocPART = 1
swOpenDocOptions_Silent = 1
swSaveAsCurrentVersion = 0
swSaveAsOptions_Silent = 1

for sf in step_files:
    if not sf.exists():
        print(f"[-] Missing: {sf.name}")
        continue
    
    out_prt = COTS_DIR / f"{sf.stem}.SLDPRT"
    print(f"\n[*] Processing: {sf.name} -> {out_prt.name}...")
    
    # OpenDoc6 handles STEP files directly
    # DocType: swDocPART (1)
    doc = app.OpenDoc6(str(sf), swDocPART, swOpenDocOptions_Silent, "", 0, 0)
    if not doc:
        print(f"[!] Failed to open {sf.name}")
        continue
    
    print(f"   [+] Opened successfully! Title: {doc.GetTitle()}")
    
    # Save as native SLDPRT
    err = 0
    warn = 0
    res = doc.SaveAs3(str(out_prt), swSaveAsCurrentVersion, swSaveAsOptions_Silent)
    print(f"   [+] Saved as SLDPRT (res={res})")
    
    # Get bounding box or mass properties
    part = doc
    # Part bounding box: GetPartBox(True)
    box = part.GetPartBox(True)
    if box:
        # box is [x_min, y_min, z_min, x_max, y_max, z_max] in meters
        dx = (box[3] - box[0]) * 1000.0
        dy = (box[4] - box[1]) * 1000.0
        dz = (box[5] - box[2]) * 1000.0
        print(f"   [+] Bounding Box: {dx:.2f} x {dy:.2f} x {dz:.2f} mm")
        print(f"       X: [{box[0]*1000:.2f}, {box[3]*1000:.2f}] mm")
        print(f"       Y: [{box[1]*1000:.2f}, {box[4]*1000:.2f}] mm")
        print(f"       Z: [{box[2]*1000:.2f}, {box[5]*1000:.2f}] mm")
    
    # Close document
    app.CloseDoc(doc.GetTitle())
    print(f"   [+] Closed {sf.name}")

print("\n[+] All STEP models converted and inspected successfully!")
