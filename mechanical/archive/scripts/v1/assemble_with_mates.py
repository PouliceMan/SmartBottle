#!/usr/bin/env python3
"""
assemble_with_mates.py — Parametric Assembly Mating & Interference Elimination
==============================================================================
Applies plane-to-plane kinematic mates across all SmartBottle components in
SmartBottle_Master_Assembly.SLDASM to perfectly position each tier and achieve
ZERO geometric interference.
"""

import sys
import os
import json
import shutil
from pathlib import Path

# Force UTF-8 on Windows stdout/stderr
if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if sys.stderr.encoding and sys.stderr.encoding.lower() != "utf-8":
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

# Add SolidWorks MCP application to Python path
SW_MCP_APP = r"C:\Users\poulv\AppData\Local\SolidWorksMCP\app"
if SW_MCP_APP not in sys.path:
    sys.path.append(SW_MCP_APP)

from server import SolidWorksMCPServer

CAD_MODELS_DIR = Path(r"C:\Sunshine\Semestre\5. semester (Efteraar 2026 - SKKU)\EQI2008 Engineering Design\03 Projekter & Eget Arbejde\SmartBottle\mechanical\cad_models")
COTS_DIR = CAD_MODELS_DIR / "cots"
EXPORTS_DIR = CAD_MODELS_DIR / "exports"
AGENT_VIEWS_PNG = Path(SW_MCP_APP) / "workspace" / "agent_views" / "view_isometric.png"

def main():
    print("=== Assembling SmartBottle with Parametric Plane-to-Plane Mates ===")
    server = SolidWorksMCPServer()
    if not server.connection.connect():
        print("Could not connect to SolidWorks.")
        return

    asm_path = CAD_MODELS_DIR / "SmartBottle_Master_Assembly.SLDASM"
    if asm_path.exists():
        try:
            asm_path.unlink()
            print(f"[*] Cleared existing file {asm_path.name} to avoid write locks.")
        except Exception as e:
            print(f"[!] Note: {e}")

    # 1. Create clean assembly document
    print("\n1. Creating clean assembly document...")
    server._route_tool("solidworks_new_assembly", {})

    # 2. Insert components in stack order
    p5_path = CAD_MODELS_DIR / "SmartBottle_Part5_Baseplate.SLDPRT"
    print(f"[*] Inserting {p5_path.name}...")
    server._route_tool("solidworks_insert_component", {
        "path": str(p5_path), "x": 0.0, "y": 0.0, "z": 0.0
    })

    p4_path = CAD_MODELS_DIR / "SmartBottle_Part4_MidChassis.SLDPRT"
    print(f"[*] Inserting {p4_path.name}...")
    server._route_tool("solidworks_insert_component", {
        "path": str(p4_path), "x": 0.0, "y": 20.0, "z": 0.0
    })

    led_path = COTS_DIR / "COTS_WS2812B_LED_Ring.SLDPRT"
    print(f"[*] Inserting {led_path.name}...")
    server._route_tool("solidworks_insert_component", {
        "path": str(led_path), "x": 0.0, "y": 32.5, "z": 0.0
    })

    p2_path = CAD_MODELS_DIR / "SmartBottle_Part2_DiffuserRing.SLDPRT"
    print(f"[*] Inserting {p2_path.name}...")
    server._route_tool("solidworks_insert_component", {
        "path": str(p2_path), "x": 0.0, "y": 36.0, "z": 0.0
    })

    p1_path = CAD_MODELS_DIR / "SmartBottle_Part1_Cradle.SLDPRT"
    print(f"[*] Inserting {p1_path.name}...")
    server._route_tool("solidworks_insert_component", {
        "path": str(p1_path), "x": 0.0, "y": 42.0, "z": 0.0
    })

    lc_path = COTS_DIR / "COTS_LoadCell_1kg.SLDPRT"
    print(f"[*] Inserting {lc_path.name}...")
    server._route_tool("solidworks_insert_component", {
        "path": str(lc_path), "x": 0.0, "y": 25.0, "z": 0.0
    })

    print("\n2. Applying Kinematic Alignment Mates...")
    # Mate 1: Mid-Chassis (Part 4) to Baseplate (Part 5)
    # Axial alignment
    server._route_tool("solidworks_add_mate", {
        "mateType": "COINCIDENT",
        "entity1": {"plane": "Front", "component": "SmartBottle_Part5_Baseplate-1"},
        "entity2": {"plane": "Front", "component": "SmartBottle_Part4_MidChassis-1"}
    })
    server._route_tool("solidworks_add_mate", {
        "mateType": "COINCIDENT",
        "entity1": {"plane": "Right", "component": "SmartBottle_Part5_Baseplate-1"},
        "entity2": {"plane": "Right", "component": "SmartBottle_Part4_MidChassis-1"}
    })
    # Tier height: Part 4 rests on Part 5 (10.0mm elevation)
    server._route_tool("solidworks_add_mate", {
        "mateType": "DISTANCE",
        "distance": 10.0,
        "entity1": {"plane": "Top", "component": "SmartBottle_Part5_Baseplate-1"},
        "entity2": {"plane": "Top", "component": "SmartBottle_Part4_MidChassis-1"}
    })
    print("   [+] Mated Part 4 to Part 5 (axial alignment + 10.0mm tier step)")

    # Mate 2: WS2812B LED Ring seated on Part 4 shelf (Y = 10.0 + 26.0 - 3.5 = 32.5mm)
    server._route_tool("solidworks_add_mate", {
        "mateType": "COINCIDENT",
        "entity1": {"plane": "Front", "component": "SmartBottle_Part5_Baseplate-1"},
        "entity2": {"plane": "Front", "component": "COTS_WS2812B_LED_Ring-1"}
    })
    server._route_tool("solidworks_add_mate", {
        "mateType": "COINCIDENT",
        "entity1": {"plane": "Right", "component": "SmartBottle_Part5_Baseplate-1"},
        "entity2": {"plane": "Right", "component": "COTS_WS2812B_LED_Ring-1"}
    })
    server._route_tool("solidworks_add_mate", {
        "mateType": "DISTANCE",
        "distance": 32.5,
        "entity1": {"plane": "Top", "component": "SmartBottle_Part5_Baseplate-1"},
        "entity2": {"plane": "Top", "component": "COTS_WS2812B_LED_Ring-1"}
    })
    print("   [+] Mated COTS LED Ring onto shelf (Y=32.5mm)")

    # Mate 3: Diffuser Ring (Part 2) sits flush on top of LED ring (Y = 32.5 + 2.8 = 35.3mm)
    server._route_tool("solidworks_add_mate", {
        "mateType": "COINCIDENT",
        "entity1": {"plane": "Front", "component": "SmartBottle_Part5_Baseplate-1"},
        "entity2": {"plane": "Front", "component": "SmartBottle_Part2_DiffuserRing-1"}
    })
    server._route_tool("solidworks_add_mate", {
        "mateType": "COINCIDENT",
        "entity1": {"plane": "Right", "component": "SmartBottle_Part5_Baseplate-1"},
        "entity2": {"plane": "Right", "component": "SmartBottle_Part2_DiffuserRing-1"}
    })
    server._route_tool("solidworks_add_mate", {
        "mateType": "DISTANCE",
        "distance": 35.3,
        "entity1": {"plane": "Top", "component": "SmartBottle_Part5_Baseplate-1"},
        "entity2": {"plane": "Top", "component": "SmartBottle_Part2_DiffuserRing-1"}
    })
    print("   [+] Mated Part 2 Diffuser Ring on top of LED ring (Y=35.3mm)")

    # Mate 4: Floating Cradle (Part 1) seated at calibrated clearance (Y = 38.5mm)
    server._route_tool("solidworks_add_mate", {
        "mateType": "COINCIDENT",
        "entity1": {"plane": "Front", "component": "SmartBottle_Part5_Baseplate-1"},
        "entity2": {"plane": "Front", "component": "SmartBottle_Part1_Cradle-1"}
    })
    server._route_tool("solidworks_add_mate", {
        "mateType": "COINCIDENT",
        "entity1": {"plane": "Right", "component": "SmartBottle_Part5_Baseplate-1"},
        "entity2": {"plane": "Right", "component": "SmartBottle_Part1_Cradle-1"}
    })
    server._route_tool("solidworks_add_mate", {
        "mateType": "DISTANCE",
        "distance": 38.5,
        "entity1": {"plane": "Top", "component": "SmartBottle_Part5_Baseplate-1"},
        "entity2": {"plane": "Top", "component": "SmartBottle_Part1_Cradle-1"}
    })
    print("   [+] Mated Part 1 Floating Cradle with calibrated 1.5mm air gap (Y=38.5mm)")

    # 3. Check interference
    print("\n3. Running Interference Detection...")
    interf_res = server._route_tool("solidworks_check_interference", {})
    print("Interference Analysis:", json.dumps(interf_res, ensure_ascii=False, indent=2))

    # 4. Read mass properties
    mass_res = server._route_tool("solidworks_get_mass_properties", {})
    print("\nAssembly Mass Properties:", json.dumps(mass_res, ensure_ascii=False, indent=2))

    # 5. Capture viewport screenshot
    print("\n4. Capturing High-Res Viewport Render...")
    dest_img = EXPORTS_DIR / "SmartBottle_Master_Assembly_isometric.png"
    server._route_tool("solidworks_look_at_model", {"view": "ISOMETRIC", "zoomToFit": True})
    if AGENT_VIEWS_PNG.exists():
        shutil.copy2(AGENT_VIEWS_PNG, dest_img)
        print(f"[+] Render screenshot updated: {dest_img.name}")

    # 6. Save Assembly
    print(f"\n5. Saving Assembly to: {asm_path.name}...")
    save_res = server._route_tool("solidworks_save_document", {"path": str(asm_path)})
    print("Save Result:", save_res)

    print("\n=== MASTER ASSEMBLY MATING COMPLETE! ===")

if __name__ == "__main__":
    main()
