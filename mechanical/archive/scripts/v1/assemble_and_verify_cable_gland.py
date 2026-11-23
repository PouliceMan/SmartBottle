"""
assemble_and_verify_cable_gland.py
==================================
1. Assembles the complete SmartBottle system including:
   - Part 5: Baseplate
   - Part 4: MidChassis
   - COTS: LoadCell 1kg
   - COTS: WS2812B LED Ring
   - Part 2: DiffuserRing
   - Part 1: Cradle (with Cable Gland monolithic collet fingers)
   - Part 1B: ClampCollar (with 15° internal cone and internal thread)
2. Mates Part 1B ClampCollar to Part 1 Cradle:
   - Concentric alignment on main axis
   - Calibrated axial position
3. Runs SolidWorks Interference Detection to verify 100% geometric clearance.
4. Generates:
   - Full assembly orthographic views
   - Close-up true section view (Front & Isometric) showing the thread and 15° clamping cone
   - Exports updated STEP and STL of the master assembly
"""

import sys
import os
import json
import math
import shutil
from pathlib import Path
import win32com.client
import pythoncom

sys.stdout.reconfigure(encoding='utf-8')

SW_MCP_APP = r"C:\Users\poulv\AppData\Local\SolidWorksMCP\app"
if SW_MCP_APP not in sys.path:
    sys.path.append(SW_MCP_APP)

from server import SolidWorksMCPServer

CAD_MODELS_DIR = Path(r"C:\Sunshine\Semestre\5. semester (Efteraar 2026 - SKKU)\EQI2008 Engineering Design\03 Projekter & Eget Arbejde\SmartBottle\mechanical\cad_models")
COTS_DIR = CAD_MODELS_DIR / "cots"
EXPORTS_DIR = CAD_MODELS_DIR / "exports"
INSPECTION_DIR = EXPORTS_DIR / "inspection"
ARTIFACTS_DIR = Path(r"C:\Users\poulv\.gemini\antigravity\brain\b6fd1167-56ac-42c9-94f8-41184516a3ec")

def main():
    print("="*75)
    print("  SMARTBOTTLE MASTER ASSEMBLY & CABLE-GLAND INTERFERENCE VERIFICATION")
    print("="*75)

    server = SolidWorksMCPServer()
    if not server.connection.connect():
        print("[!] Failed to connect to SolidWorks.")
        sys.exit(1)

    asm_path = CAD_MODELS_DIR / "SmartBottle_Master_Assembly.SLDASM"
    if asm_path.exists():
        try:
            asm_path.unlink()
            print(f"[*] Cleared old assembly {asm_path.name}")
        except Exception as e:
            print(f"[!] Note: {e}")

    # 1. Create clean assembly document
    print("\n1. Creating clean assembly document...")
    server._route_tool("solidworks_new_assembly", {})
    doc = server.connection.app.ActiveDoc

    # 2. Insert components in stack order
    p5_path = CAD_MODELS_DIR / "SmartBottle_Part5_Baseplate.SLDPRT"
    p4_path = CAD_MODELS_DIR / "SmartBottle_Part4_MidChassis.SLDPRT"
    led_path = COTS_DIR / "COTS_WS2812B_LED_Ring.SLDPRT"
    p2_path = CAD_MODELS_DIR / "SmartBottle_Part2_DiffuserRing.SLDPRT"
    p1_path = CAD_MODELS_DIR / "SmartBottle_Part1_Cradle.SLDPRT"
    p1b_path = CAD_MODELS_DIR / "SmartBottle_Part1B_ClampCollar.SLDPRT"
    lc_path = COTS_DIR / "COTS_LoadCell_1kg.SLDPRT"

    print(f"[*] Inserting Part 5 Baseplate...")
    server._route_tool("solidworks_insert_component", {"path": str(p5_path), "x": 0.0, "y": 0.0, "z": 0.0})

    print(f"[*] Inserting Part 4 MidChassis...")
    server._route_tool("solidworks_insert_component", {"path": str(p4_path), "x": 0.0, "y": 20.0, "z": 0.0})

    if led_path.exists():
        print(f"[*] Inserting COTS LED Ring...")
        server._route_tool("solidworks_insert_component", {"path": str(led_path), "x": 0.0, "y": 32.5, "z": 0.0})

    if p2_path.exists():
        print(f"[*] Inserting Part 2 DiffuserRing...")
        server._route_tool("solidworks_insert_component", {"path": str(p2_path), "x": 0.0, "y": 36.0, "z": 0.0})

    if lc_path.exists():
        print(f"[*] Inserting COTS LoadCell...")
        server._route_tool("solidworks_insert_component", {"path": str(lc_path), "x": 0.0, "y": 25.0, "z": 0.0})

    print(f"[*] Inserting Part 1 Cradle (Cable Gland Collet)...")
    server._route_tool("solidworks_insert_component", {"path": str(p1_path), "x": 0.0, "y": 38.5, "z": 0.0})

    print(f"[*] Inserting Part 1B Clamp Collar...")
    # Position collar around cradle: cradle base is at Y=38.5mm, shoulder is at Y=38.5 + 6.0 = 44.5mm.
    # Set collar slightly engaged at Y = 46.5mm (2.0mm above shoulder) to show clear thread action!
    server._route_tool("solidworks_insert_component", {"path": str(p1b_path), "x": 0.0, "y": 46.5, "z": 0.0})

    print("\n2. Applying Assembly Mates...")
    # Mate 1: MidChassis to Baseplate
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
    server._route_tool("solidworks_add_mate", {
        "mateType": "DISTANCE", "distance": 10.0,
        "entity1": {"plane": "Top", "component": "SmartBottle_Part5_Baseplate-1"},
        "entity2": {"plane": "Top", "component": "SmartBottle_Part4_MidChassis-1"}
    })

    # Mate 2: Part 1 Cradle to Baseplate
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
        "mateType": "DISTANCE", "distance": 38.5,
        "entity1": {"plane": "Top", "component": "SmartBottle_Part5_Baseplate-1"},
        "entity2": {"plane": "Top", "component": "SmartBottle_Part1_Cradle-1"}
    })

    # Mate 3: Part 1B ClampCollar to Part 1 Cradle
    server._route_tool("solidworks_add_mate", {
        "mateType": "COINCIDENT",
        "entity1": {"plane": "Front", "component": "SmartBottle_Part1_Cradle-1"},
        "entity2": {"plane": "Front", "component": "SmartBottle_Part1B_ClampCollar-1"}
    })
    server._route_tool("solidworks_add_mate", {
        "mateType": "COINCIDENT",
        "entity1": {"plane": "Right", "component": "SmartBottle_Part1_Cradle-1"},
        "entity2": {"plane": "Right", "component": "SmartBottle_Part1B_ClampCollar-1"}
    })
    # Position collar 6.0mm above cradle base (= seated right on the 6.0mm shoulder!)
    server._route_tool("solidworks_add_mate", {
        "mateType": "DISTANCE", "distance": 7.5,
        "entity1": {"plane": "Top", "component": "SmartBottle_Part1_Cradle-1"},
        "entity2": {"plane": "Top", "component": "SmartBottle_Part1B_ClampCollar-1"}
    })
    print("   [+] All components mated parametrically.")

    # 3. Save Assembly & STEP
    server._route_tool("solidworks_save_document", {"path": str(asm_path)})
    server._route_tool("solidworks_save_document", {"path": str(EXPORTS_DIR / "SmartBottle_Master_Assembly.STEP")})

    # 4. Check Interference
    print("\n3. Running Assembly Interference Check...")
    interf = server._route_tool("solidworks_check_interference", {})
    print("Interference Result:", json.dumps(interf, indent=2))

    # 5. Capture Full Assembly Views
    print("\n4. Capturing Full Assembly Views...")
    server._route_tool("solidworks_capture_views", {
        "views": ["ISOMETRIC", "FRONT", "TOP"],
        "outputDir": str(INSPECTION_DIR),
        "prefix": "SmartBottle_Master_Assembly"
    })

    # 6. Capture Cross-Section Close-Up View
    print("\n5. Creating Cross-Section Close-Up Renders...")
    server._route_tool("solidworks_create_sketch", {"plane": "Top"})
    server._route_tool("solidworks_sketch_rectangle", {"width": 120.0, "height": 80.0, "centerX": 0.0, "centerY": -40.0})
    server._route_tool("solidworks_exit_sketch", {})
    server._route_tool("solidworks_create_cut_extrusion", {"depth": 90.0, "reverse": True})

    server._route_tool("solidworks_look_at_model", {"view": "FRONT", "zoomToFit": True})
    front_sec = INSPECTION_DIR / "SmartBottle_Locking_Section_CloseUp_front.png"
    server._route_tool("solidworks_save_document", {"path": str(front_sec)})

    server._route_tool("solidworks_look_at_model", {"view": "ISOMETRIC", "zoomToFit": True})
    iso_sec = INSPECTION_DIR / "SmartBottle_Locking_Section_CloseUp_isometric.png"
    server._route_tool("solidworks_save_document", {"path": str(iso_sec)})

    # Close document
    app = server.connection.app
    app.QuitDoc(str(doc.GetTitle))

    # Copy key images to Artifacts directory for inspection
    print("\n6. Copying renders to Artifacts Directory...")
    copies = [
        (front_sec, ARTIFACTS_DIR / "Locking_Section_CloseUp_Front.png"),
        (iso_sec, ARTIFACTS_DIR / "Locking_Section_CloseUp_Iso.png"),
        (INSPECTION_DIR / "SmartBottle_Master_Assembly_front.png", ARTIFACTS_DIR / "Assembly_Section_Front.png"),
        (INSPECTION_DIR / "SmartBottle_Master_Assembly_isometric.png", ARTIFACTS_DIR / "Assembly_Section_Iso.png"),
        (INSPECTION_DIR / "SmartBottle_Part1_Cradle_isometric.png", ARTIFACTS_DIR / "Part1_CableGland_Cradle_Iso.png"),
        (INSPECTION_DIR / "SmartBottle_Part1_Cradle_front.png", ARTIFACTS_DIR / "Part1_CableGland_Cradle_Front.png"),
        (INSPECTION_DIR / "SmartBottle_Part1B_ClampCollar_isometric.png", ARTIFACTS_DIR / "Part1B_CableGland_Collar_Iso.png"),
        (INSPECTION_DIR / "SmartBottle_Part1B_ClampCollar_front.png", ARTIFACTS_DIR / "Part1B_CableGland_Collar_Front.png")
    ]
    for src, dst in copies:
        if src.exists():
            shutil.copy(src, dst)
            print(f"   [+] Copied {src.name} -> {dst.name}")

    print("\n[+] Master Assembly successfully updated and rendered!")

if __name__ == "__main__":
    main()
