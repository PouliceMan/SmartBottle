#!/usr/bin/env python3
"""
export_neutral_cad.py — Generates STEP and STL exports for 3D printing & manufacturing
"""

import sys
from pathlib import Path

SW_MCP_APP = r"C:\Users\poulv\AppData\Local\SolidWorksMCP\app"
if SW_MCP_APP not in sys.path:
    sys.path.append(SW_MCP_APP)

from server import SolidWorksMCPServer

CAD_MODELS_DIR = Path(r"C:\Sunshine\Semestre\5. semester (Efteraar 2026 - SKKU)\EQI2008 Engineering Design\03 Projekter & Eget Arbejde\SmartBottle\mechanical\cad_models")
EXPORTS_DIR = CAD_MODELS_DIR / "exports"

PARTS = [
    "SmartBottle_Part1_Cradle.SLDPRT",
    "SmartBottle_Part1B_ClampCollar.SLDPRT",
    "SmartBottle_Part2_DiffuserRing.SLDPRT",
    "SmartBottle_Part4_MidChassis.SLDPRT",
    "SmartBottle_Part5_Baseplate.SLDPRT",
]

def main():
    print("=== Exporting Manufacturing Packages (STEP & STL) ===")
    server = SolidWorksMCPServer()
    if not server.connection.connect():
        print("Could not connect to SolidWorks.")
        return

    for part_name in PARTS:
        part_path = CAD_MODELS_DIR / part_name
        stem = part_path.stem
        step_path = EXPORTS_DIR / f"{stem}.STEP"
        stl_path = EXPORTS_DIR / f"{stem}.STL"

        print(f"\n[*] Opening {part_name}...")
        server._route_tool("solidworks_open_document", {"path": str(part_path)})

        print(f"    -> Exporting STEP: {step_path.name}")
        server._route_tool("solidworks_save_document", {"path": str(step_path)})

        print(f"    -> Exporting STL: {stl_path.name}")
        server._route_tool("solidworks_save_document", {"path": str(stl_path)})
        server._route_tool("solidworks_close_document", {})

    print("\n[+] All manufacturing exports created successfully!")
    try:
        app = server.connection.app
        app.QuitDoc(str(app.ActiveDoc.GetTitle()))
        app.ExitApp()
    except Exception:
        pass

if __name__ == "__main__":
    main()
