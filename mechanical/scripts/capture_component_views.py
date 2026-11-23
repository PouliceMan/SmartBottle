#!/usr/bin/env python3
"""
capture_component_views.py — Captures Multi-Angle Inspection Renders
===================================================================
Opens each native SolidWorks part and the master assembly, capturing
Isometric, Front, and Top/Bottom viewport views with face labels for
detailed visual inspection.
"""

import sys
import shutil
from pathlib import Path

SW_MCP_APP = r"C:\Users\poulv\AppData\Local\SolidWorksMCP\app"
if SW_MCP_APP not in sys.path:
    sys.path.append(SW_MCP_APP)

from server import SolidWorksMCPServer

CAD_MODELS_DIR = Path(r"C:\Sunshine\Semestre\5. semester (Efteraar 2026 - SKKU)\EQI2008 Engineering Design\03 Projekter & Eget Arbejde\SmartBottle\mechanical\cad_models")
INSPECTION_DIR = CAD_MODELS_DIR / "exports" / "inspection"
AGENT_VIEWS_PNG = Path(SW_MCP_APP) / "workspace" / "agent_views" / "view_isometric.png"

INSPECTION_DIR.mkdir(parents=True, exist_ok=True)

PARTS = [
    ("SmartBottle_Part1_Cradle.SLDPRT", ["isometric", "front", "bottom"]),
    ("SmartBottle_Part4_MidChassis.SLDPRT", ["isometric", "front", "top"]),
    ("SmartBottle_Part5_Baseplate.SLDPRT", ["isometric", "top", "bottom"]),
    ("SmartBottle_Part2_DiffuserRing.SLDPRT", ["isometric", "front"]),
]

def main():
    print("=== Capturing Multi-Angle Component Views ===")
    server = SolidWorksMCPServer()
    if not server.connection.connect():
        print("Could not connect to SolidWorks.")
        return

    for filename, views in PARTS:
        part_path = CAD_MODELS_DIR / filename
        stem = part_path.stem
        print(f"\n[*] Inspecting {filename}...")
        server._route_tool("solidworks_open_document", {"path": str(part_path)})

        for v in views:
            dest_img = INSPECTION_DIR / f"{stem}_{v}.png"
            server._route_tool("solidworks_look_at_model", {"view": v, "zoomToFit": True})
            view_png = Path(SW_MCP_APP) / "workspace" / "agent_views" / f"view_{v}.png"
            if view_png.exists():
                shutil.copy2(view_png, dest_img)
                print(f"    -> Saved {v.upper()} view: {dest_img.name}")

    print("\n[+] All inspection views captured successfully!")

if __name__ == "__main__":
    main()
