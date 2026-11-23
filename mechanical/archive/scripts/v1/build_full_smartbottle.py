#!/usr/bin/env python3
"""
build_full_smartbottle.py — Complete Parametric CAD Automation for SmartBottle
=============================================================================
Builds all 4 custom fabricated parts, hardware fasteners, and the top-level
master assembly in SOLIDWORKS 2025 via the SolidWorks MCP COM API suite.
"""

import sys
import os
import json
import shutil
import time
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

# Workspace CAD directory
CAD_MODELS_DIR = Path(r"C:\Sunshine\Semestre\5. semester (Efteraar 2026 - SKKU)\EQI2008 Engineering Design\03 Projekter & Eget Arbejde\SmartBottle\mechanical\cad_models")
COTS_DIR = CAD_MODELS_DIR / "cots"
EXPORTS_DIR = CAD_MODELS_DIR / "exports"
AGENT_VIEWS_PNG = Path(SW_MCP_APP) / "workspace" / "agent_views" / "view_isometric.png"

CAD_MODELS_DIR.mkdir(parents=True, exist_ok=True)
COTS_DIR.mkdir(parents=True, exist_ok=True)
EXPORTS_DIR.mkdir(parents=True, exist_ok=True)


class SmartBottleCADBuilder:
    """Automates creation of the entire SmartBottle CAD hierarchy."""

    def __init__(self):
        print("[*] Initializing SolidWorks MCP Engine...")
        self.server = SolidWorksMCPServer()
        self.connected = False

    def connect(self) -> bool:
        if self.connected:
            return True
        print("[*] Connecting to SOLIDWORKS COM interface...")
        if self.server.connection.connect():
            app = self.server.connection.app
            print(f"[+] Connected to SOLIDWORKS {app.RevisionNumber} successfully!")
            self.connected = True
            return True
        else:
            print("[!] ERROR: Could not connect to SolidWorks.")
            return False

    def run_tool(self, tool_name: str, args: dict) -> dict:
        """Route tool to MCP server module and return parsed JSON."""
        if not self.connected:
            if not self.connect():
                return {"error": "Not connected to SolidWorks"}
        try:
            raw_res = self.server._route_tool(tool_name, args)
            if isinstance(raw_res, str):
                try:
                    return json.loads(raw_res)
                except json.JSONDecodeError:
                    return {"result": raw_res}
            return raw_res
        except Exception as e:
            print(f"[!] Tool execution error in '{tool_name}': {e}")
            return {"error": str(e)}

    def inspect_and_save(self, target_path: Path, is_assembly: bool = False):
        """Saves active document, reads mass properties, and captures screenshot."""
        print(f"\n--> Saving to: {target_path.name}...")
        self.run_tool("solidworks_save_document", {"path": str(target_path)})

        # Mass properties
        mass_res = self.run_tool("solidworks_get_mass_properties", {})
        if "mass_g" in mass_res:
            print(f"[+] Mass: {mass_res['mass_g']:.2f} g, Volume: {mass_res.get('volume_mm3', 0):.2f} mm^3")

        # Viewport screenshot
        dest_img = EXPORTS_DIR / f"{target_path.stem}_isometric.png"
        self.run_tool("solidworks_look_at_model", {
            "view": "ISOMETRIC",
            "zoomToFit": True
        })
        if AGENT_VIEWS_PNG.exists():
            shutil.copy2(AGENT_VIEWS_PNG, dest_img)
            print(f"[+] Control Screenshot: {dest_img.name}")
        return mass_res

    # -----------------------------------------------------------------------
    # Part 5: Baseplate & Power Tray (OD 86mm x 10mm)
    # -----------------------------------------------------------------------
    def build_part5(self):
        print("\n" + "="*60)
        print("  BUILDING PART 5: Baseplate & Power Tray")
        print("="*60)
        p5_path = CAD_MODELS_DIR / "SmartBottle_Part5_Baseplate.SLDPRT"

        # 1. Base Cylinder
        self.run_tool("solidworks_new_part", {})
        self.run_tool("solidworks_create_sketch", {"plane": "Top"})
        self.run_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 43.0})
        self.run_tool("solidworks_exit_sketch", {})
        self.run_tool("solidworks_create_extrusion", {"depth": 10.0, "reverse": False})

        # 2. LiPo Battery Well (52 x 35 x 6.2mm cut on Top face)
        self.run_tool("solidworks_create_sketch", {"faceX": 0.0, "faceY": 10.0, "faceZ": 0.0})
        self.run_tool("solidworks_sketch_rectangle", {"width": 52.0, "height": 35.0, "centerX": 0.0, "centerY": 0.0})
        self.run_tool("solidworks_exit_sketch", {})
        self.run_tool("solidworks_create_cut_extrusion", {"depth": 6.2})

        # 3. TP4056 Charger Well (18 x 22 x 4.0mm cut on Top face)
        self.run_tool("solidworks_create_sketch", {"faceX": 0.0, "faceY": 10.0, "faceZ": 24.0})
        self.run_tool("solidworks_sketch_rectangle", {"width": 18.0, "height": 22.0, "centerX": 0.0, "centerY": 24.0})
        self.run_tool("solidworks_exit_sketch", {})
        self.run_tool("solidworks_create_cut_extrusion", {"depth": 4.0})

        # 4. Qi Inductive Receiver Pocket (Ø49.0 x 1.5mm cut on Top Plane, cutting upward)
        self.run_tool("solidworks_create_sketch", {"plane": "Top"})
        self.run_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 24.5})
        self.run_tool("solidworks_exit_sketch", {})
        self.run_tool("solidworks_create_cut_extrusion", {"depth": 1.5, "reverse": False})

        # 5. Underside Friction Ring Groove (OD 82.5mm, ID 77.5mm x 1.2mm cut on Top Plane)
        self.run_tool("solidworks_create_sketch", {"plane": "Top"})
        self.run_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 41.25})
        self.run_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 38.75})
        self.run_tool("solidworks_exit_sketch", {})
        self.run_tool("solidworks_create_cut_extrusion", {"depth": 1.2, "reverse": False})

        # 6. 3x M3 Clearance Holes on PCD Ø79.0mm (Through All)
        self.run_tool("solidworks_create_sketch", {"plane": "Top"})
        self.run_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 39.5, "radius": 1.7})
        self.run_tool("solidworks_sketch_circle", {"centerX": 34.208, "centerY": -19.75, "radius": 1.7})
        self.run_tool("solidworks_sketch_circle", {"centerX": -34.208, "centerY": -19.75, "radius": 1.7})
        self.run_tool("solidworks_exit_sketch", {})
        self.run_tool("solidworks_create_cut_extrusion", {"depth": 10.0, "endCondition": "THROUGH_ALL"})

        self.inspect_and_save(p5_path)

    # -----------------------------------------------------------------------
    # Part 4: Mid-Chassis & Electronics Enclosure (OD 86mm x 26mm)
    # -----------------------------------------------------------------------
    def build_part4(self):
        print("\n" + "="*60)
        print("  BUILDING PART 4: Mid-Chassis & Enclosure")
        print("="*60)
        p4_path = CAD_MODELS_DIR / "SmartBottle_Part4_MidChassis.SLDPRT"

        # 1. Base Cylinder (OD 86mm x 26mm)
        self.run_tool("solidworks_new_part", {})
        self.run_tool("solidworks_create_sketch", {"plane": "Top"})
        self.run_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 43.0})
        self.run_tool("solidworks_exit_sketch", {})
        self.run_tool("solidworks_create_extrusion", {"depth": 26.0, "reverse": False})

        # 2. Main Internal Hollow (Ø81.2mm x 23.6mm cut, leaves 2.4mm wall & floor)
        self.run_tool("solidworks_create_sketch", {"faceX": 0.0, "faceY": 26.0, "faceZ": 0.0})
        self.run_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 40.6})
        self.run_tool("solidworks_exit_sketch", {})
        self.run_tool("solidworks_create_cut_extrusion", {"depth": 23.6})

        # 3. Load Cell Anchor Pedestal (18 x 16 x 15mm boss on inside floor at Y=2.4)
        self.run_tool("solidworks_create_sketch", {"faceX": 0.0, "faceY": 2.4, "faceZ": 0.0})
        self.run_tool("solidworks_sketch_rectangle", {"width": 18.0, "height": 16.0, "centerX": 0.0, "centerY": -24.0})
        self.run_tool("solidworks_exit_sketch", {})
        self.run_tool("solidworks_create_extrusion", {"depth": 15.0, "merge": True})

        # 4. Load Cell Brass Insert Pilot Holes (2x Ø4.2mm x 6mm deep @ 15mm pitch)
        # Pedestal top in model space is at Y=17.4, Z=+24.0
        self.run_tool("solidworks_create_sketch", {"faceX": 0.0, "faceY": 17.4, "faceZ": 24.0})
        self.run_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": -7.5, "radius": 2.1})
        self.run_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 7.5, "radius": 2.1})
        self.run_tool("solidworks_exit_sketch", {})
        self.run_tool("solidworks_create_cut_extrusion", {"depth": 6.0})

        # 5. LED Ring Shelf (Recess OD 86mm, ID 72mm x 3.5mm depth)
        self.run_tool("solidworks_create_sketch", {"faceX": 41.5, "faceY": 26.0, "faceZ": 0.0})
        self.run_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 43.0})
        self.run_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 36.0})
        self.run_tool("solidworks_exit_sketch", {})
        self.run_tool("solidworks_create_cut_extrusion", {"depth": 3.5})

        # 6. Mechanical Overload Protection Stop Boss (14 x 14 x 14.65mm boss on floor)
        self.run_tool("solidworks_create_sketch", {"faceX": 0.0, "faceY": 2.4, "faceZ": 0.0})
        self.run_tool("solidworks_sketch_rectangle", {"width": 14.0, "height": 14.0, "centerX": 0.0, "centerY": 15.0})
        self.run_tool("solidworks_exit_sketch", {})
        self.run_tool("solidworks_create_extrusion", {"depth": 14.65, "merge": True})

        # 7. Lower Fastening Holes (3x Ø4.2mm x 6mm deep on Top Plane PCD Ø79mm)
        self.run_tool("solidworks_create_sketch", {"plane": "Top"})
        self.run_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 39.5, "radius": 2.1})
        self.run_tool("solidworks_sketch_circle", {"centerX": 34.208, "centerY": -19.75, "radius": 2.1})
        self.run_tool("solidworks_sketch_circle", {"centerX": -34.208, "centerY": -19.75, "radius": 2.1})
        self.run_tool("solidworks_exit_sketch", {})
        self.run_tool("solidworks_create_cut_extrusion", {"depth": 6.0, "reverse": False})

        self.inspect_and_save(p4_path)

    # -----------------------------------------------------------------------
    # Part 2: Radial Light Guide & Prism Ring (OD 85.8mm, ID 72.2mm x 3mm)
    # -----------------------------------------------------------------------
    def build_part2(self):
        print("\n" + "="*60)
        print("  BUILDING PART 2: Radial Light Guide & Prism Ring")
        print("="*60)
        p2_path = CAD_MODELS_DIR / "SmartBottle_Part2_DiffuserRing.SLDPRT"

        # 1. Annular Ring Extrusion (OD 85.8, ID 72.2 x 3.0mm)
        self.run_tool("solidworks_new_part", {})
        self.run_tool("solidworks_create_sketch", {"plane": "Top"})
        self.run_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 42.9})
        self.run_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 36.1})
        self.run_tool("solidworks_exit_sketch", {})
        self.run_tool("solidworks_create_extrusion", {"depth": 3.0, "reverse": False})

        self.inspect_and_save(p2_path)

    # -----------------------------------------------------------------------
    # Part 1: Floating Cradle (OD 86mm x 22mm)
    # -----------------------------------------------------------------------
    def build_part1(self):
        print("\n" + "="*60)
        print("  BUILDING PART 1: Floating Cradle")
        print("="*60)
        p1_path = CAD_MODELS_DIR / "SmartBottle_Part1_Cradle.SLDPRT"

        # 1. Base Puck (OD 86mm x 22mm)
        self.run_tool("solidworks_new_part", {})
        self.run_tool("solidworks_create_sketch", {"plane": "Top"})
        self.run_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 43.0})
        self.run_tool("solidworks_exit_sketch", {})
        self.run_tool("solidworks_create_extrusion", {"depth": 22.0, "reverse": False})

        # 2. Tumbler Well Recess (Ø74.0mm x 16.0mm cut on Top face)
        self.run_tool("solidworks_create_sketch", {"faceX": 0.0, "faceY": 22.0, "faceZ": 0.0})
        self.run_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 37.0})
        self.run_tool("solidworks_exit_sketch", {})
        self.run_tool("solidworks_create_cut_extrusion", {"depth": 16.0})

        # 3. Underside Load Cell Cantilever Interface Boss (14 x 14 x 2.5mm downward from Top plane)
        self.run_tool("solidworks_create_sketch", {"plane": "Top"})
        self.run_tool("solidworks_sketch_rectangle", {"width": 14.0, "height": 14.0, "centerX": 0.0, "centerY": 15.0})
        self.run_tool("solidworks_exit_sketch", {})
        self.run_tool("solidworks_create_extrusion", {"depth": 2.5, "reverse": True, "merge": True})

        # 4. Underside Fastening Holes (2x Ø3.4mm through boss @ 15mm pitch)
        self.run_tool("solidworks_create_sketch", {"plane": "Top"})
        self.run_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 7.5, "radius": 1.7})
        self.run_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 22.5, "radius": 1.7})
        self.run_tool("solidworks_exit_sketch", {})
        self.run_tool("solidworks_create_cut_extrusion", {"depth": 10.0, "reverse": False})

        # 5. Underside Diffraction Ring Channel (OD 86mm, ID 72mm x 3.2mm cut from Top plane)
        self.run_tool("solidworks_create_sketch", {"plane": "Top"})
        self.run_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 43.0})
        self.run_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 36.0})
        self.run_tool("solidworks_exit_sketch", {})
        self.run_tool("solidworks_create_cut_extrusion", {"depth": 3.2, "reverse": False})

        self.inspect_and_save(p1_path)

    # -----------------------------------------------------------------------
    # Fasteners Catalog
    # -----------------------------------------------------------------------
    def build_fasteners(self):
        print("\n" + "="*60)
        print("  BUILDING FASTENERS: M3 Screws & Brass Inserts")
        print("="*60)
        
        # M3x12 DIN 7991 Countersunk Screw
        m3_12_path = COTS_DIR / "COTS_M3x12_Countersunk_Screw.SLDPRT"
        self.run_tool("solidworks_new_part", {})
        self.run_tool("solidworks_create_sketch", {"plane": "Top"})
        self.run_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 1.5})
        self.run_tool("solidworks_exit_sketch", {})
        self.run_tool("solidworks_create_extrusion", {"depth": 12.0, "reverse": False})
        self.inspect_and_save(m3_12_path)

        # M3x8 Socket Head Cap Screw
        m3_8_path = COTS_DIR / "COTS_M3x8_SHCS_Screw.SLDPRT"
        self.run_tool("solidworks_new_part", {})
        self.run_tool("solidworks_create_sketch", {"plane": "Top"})
        self.run_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 1.5})
        self.run_tool("solidworks_exit_sketch", {})
        self.run_tool("solidworks_create_extrusion", {"depth": 8.0, "reverse": False})
        self.inspect_and_save(m3_8_path)

        # M3 Brass Heat-Set Insert (OD 4.2 x 5.0mm, ID 2.5mm hole)
        insert_path = COTS_DIR / "COTS_M3_Brass_Insert.SLDPRT"
        self.run_tool("solidworks_new_part", {})
        self.run_tool("solidworks_create_sketch", {"plane": "Top"})
        self.run_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 2.1})
        self.run_tool("solidworks_exit_sketch", {})
        self.run_tool("solidworks_create_extrusion", {"depth": 5.0, "reverse": False})
        # Cut inner hole
        self.run_tool("solidworks_create_sketch", {"plane": "Top"})
        self.run_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 1.25})
        self.run_tool("solidworks_exit_sketch", {})
        self.run_tool("solidworks_create_cut_extrusion", {"depth": 5.0, "endCondition": "THROUGH_ALL"})
        self.inspect_and_save(insert_path)

    # -----------------------------------------------------------------------
    # Master Assembly
    # -----------------------------------------------------------------------
    def build_master_assembly(self):
        print("\n" + "="*60)
        print("  BUILDING MASTER ASSEMBLY: SmartBottle_Master_Assembly.SLDASM")
        print("="*60)
        asm_path = CAD_MODELS_DIR / "SmartBottle_Master_Assembly.SLDASM"

        # 1. Create new assembly
        self.run_tool("solidworks_new_assembly", {})

        # 2. Insert Baseplate (Part 5) grounded at origin
        p5_path = CAD_MODELS_DIR / "SmartBottle_Part5_Baseplate.SLDPRT"
        print(f"[*] Inserting {p5_path.name}...")
        self.run_tool("solidworks_insert_component", {
            "path": str(p5_path),
            "x": 0.0, "y": 0.0, "z": 0.0
        })

        # 3. Insert Mid-Chassis (Part 4)
        p4_path = CAD_MODELS_DIR / "SmartBottle_Part4_MidChassis.SLDPRT"
        print(f"[*] Inserting {p4_path.name}...")
        self.run_tool("solidworks_insert_component", {
            "path": str(p4_path),
            "x": 0.0, "y": 10.0, "z": 0.0
        })

        # 4. Insert Diffuser Ring (Part 2)
        p2_path = CAD_MODELS_DIR / "SmartBottle_Part2_DiffuserRing.SLDPRT"
        print(f"[*] Inserting {p2_path.name}...")
        self.run_tool("solidworks_insert_component", {
            "path": str(p2_path),
            "x": 0.0, "y": 32.5, "z": 0.0
        })

        # 5. Insert Floating Cradle (Part 1)
        p1_path = CAD_MODELS_DIR / "SmartBottle_Part1_Cradle.SLDPRT"
        print(f"[*] Inserting {p1_path.name}...")
        self.run_tool("solidworks_insert_component", {
            "path": str(p1_path),
            "x": 0.0, "y": 35.5, "z": 0.0
        })

        # 6. Insert COTS Load Cell
        lc_path = COTS_DIR / "COTS_LoadCell_1kg.SLDPRT"
        print(f"[*] Inserting {lc_path.name}...")
        self.run_tool("solidworks_insert_component", {
            "path": str(lc_path),
            "x": 0.0, "y": 17.4, "z": 4.5
        })

        # 7. Insert WS2812B LED Ring
        led_path = COTS_DIR / "COTS_WS2812B_LED_Ring.SLDPRT"
        print(f"[*] Inserting {led_path.name}...")
        self.run_tool("solidworks_insert_component", {
            "path": str(led_path),
            "x": 0.0, "y": 22.5, "z": 0.0
        })

        # 8. Check interference
        print("\n[*] Checking assembly interference...")
        interf_res = self.run_tool("solidworks_check_interference", {})
        print("Interference summary:", json.dumps(interf_res, ensure_ascii=False))

        # 9. Save assembly & render
        self.inspect_and_save(asm_path, is_assembly=True)
        print("\n[+] SMARTBOTTLE MASTER ASSEMBLY COMPLETED SUCCESSFULLY!")


def main():
    builder = SmartBottleCADBuilder()
    if not builder.connect():
        print("[!] Aborting CAD build.")
        return

    # Build sequence
    builder.build_part5()
    builder.build_part4()
    builder.build_part2()
    builder.build_part1()
    builder.build_fasteners()
    builder.build_master_assembly()

    print("\n" + "="*60)
    print("  ALL SMARTBOTTLE CAD MODELS GENERATED SUCCESSFULLY!")
    print("="*60)


if __name__ == "__main__":
    main()
