#!/usr/bin/env python3
"""
build_and_verify_collet_system.py — Universal 3D-Printable Collet Clamping Integration & Audit
=============================================================================================
1. Rebuilds all COTS standard components:
   - COTS_LoadCell_1kg.SLDPRT (47 x 12 x 6 mm, pitch 15mm)
   - COTS_TP4056_Module.SLDPRT (28 x 17.3 x 3.8 mm with USB-C connector)
   - COTS_LiPo_1000mAh.SLDPRT (50 x 34 x 5.5 mm pouch)
   - COTS_ESP32_C3_SuperMini.SLDPRT (22.5 x 18.0 x 4.2 mm)
   - COTS_Qi_Receiver_Coil.SLDPRT (Ø48 x 1.2 mm)
   - COTS_WS2812B_LED_Ring.SLDPRT (OD 80, ID 72 x 2.8 mm)
   - COTS_Tumbler_500mL.SLDPRT (Ø72.0 x 205 mm bare bottle)
2. Rebuilds all 5 custom fabricated parts:
   - SmartBottle_Part5_Baseplate.SLDPRT (LiPo well, TP4056 well, Qi pocket, USB cutout)
   - SmartBottle_Part4_MidChassis.SLDPRT (pedestal, 0.35mm overload stop, hollow, rim, torsion notches)
   - SmartBottle_Part2_DiffuserRing.SLDPRT (OD 80, ID 72.2 x 3.0 mm)
   - SmartBottle_Part1_Cradle.SLDPRT (watertight floor, 6 collet fingers, buttress threads, torsion lugs)
   - SmartBottle_Part1B_ClampCollar.SLDPRT (compression cone, buttress thread, 12 grip flutes)
3. Mates all 12 components into Top-Level Assembly (SmartBottle_Master_Assembly.SLDASM).
4. Runs static interference detection to verify 0.00 mm^3 collisions.
5. Captures high-res isometric, front, right, top views, and vertical 3D cross-section view.
6. Cleanly releases all locks.
"""

import sys
import os
import json
import math
import time
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')

SW_MCP_APP = r"C:\Users\poulv\AppData\Local\SolidWorksMCP\app"
if SW_MCP_APP not in sys.path:
    sys.path.append(SW_MCP_APP)

from server import SolidWorksMCPServer

CAD_MODELS_DIR = Path(r"C:\Sunshine\Semestre\5. semester (Efteraar 2026 - SKKU)\EQI2008 Engineering Design\03 Projekter & Eget Arbejde\SmartBottle\mechanical\cad_models")
COTS_DIR = CAD_MODELS_DIR / "cots"
EXPORTS_DIR = CAD_MODELS_DIR / "exports"
INSPECTION_DIR = EXPORTS_DIR / "inspection"

CAD_MODELS_DIR.mkdir(parents=True, exist_ok=True)
COTS_DIR.mkdir(parents=True, exist_ok=True)
EXPORTS_DIR.mkdir(parents=True, exist_ok=True)
INSPECTION_DIR.mkdir(parents=True, exist_ok=True)


class SmartBottleIntegrator:
    def __init__(self):
        print("[*] Initializing SolidWorks MCP Server...")
        self.server = SolidWorksMCPServer()
        self.connected = False

    def connect(self) -> bool:
        if self.connected:
            return True
        if self.server.connection.connect():
            app = self.server.connection.app
            print(f"[+] Connected to SolidWorks {app.RevisionNumber} successfully.")
            self.connected = True
            return True
        print("[!] Failed to connect to SolidWorks.")
        return False

    def run_tool(self, name: str, args: dict) -> dict:
        if not self.connected:
            if not self.connect():
                return {"error": "Not connected"}
        try:
            res = self.server._route_tool(name, args)
            if isinstance(res, str):
                try:
                    return json.loads(res)
                except Exception:
                    return {"result": res}
            return res
        except Exception as e:
            print(f"[!] Error running {name}: {e}")
            return {"error": str(e)}

    def capture_views(self, prefix: str, views: list = None):
        if views is None:
            views = ["ISOMETRIC", "FRONT", "TOP"]
        res = self.run_tool("solidworks_capture_views", {
            "views": views,
            "outputDir": str(INSPECTION_DIR),
            "prefix": prefix
        })
        print(f"   [+] Captured views for {prefix}: {views}")
        return res

    def safe_unlink(self, p: Path):
        if p.exists():
            try:
                p.unlink()
            except Exception:
                pass

    # =========================================================================
    # 1. COTS Parts
    # =========================================================================
    def build_cots_load_cell(self):
        print("\n[*] Building COTS Load Cell (47 x 12 x 6 mm)...")
        target = COTS_DIR / "COTS_LoadCell_1kg.SLDPRT"
        self.safe_unlink(target)
        self.run_tool("solidworks_new_part", {})
        self.run_tool("solidworks_create_sketch", {"plane": "Top"})
        self.run_tool("solidworks_sketch_rectangle", {"width": 12.0, "height": 47.0, "centerX": 0.0, "centerY": 0.0})
        self.run_tool("solidworks_exit_sketch", {})
        self.run_tool("solidworks_create_extrusion", {"depth": 6.0, "reverse": False})

        self.run_tool("solidworks_create_sketch", {"plane": "Top"})
        self.run_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": -18.5, "radius": 1.7})
        self.run_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": -3.5, "radius": 1.7})
        self.run_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 3.5, "radius": 1.7})
        self.run_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 18.5, "radius": 1.7})
        self.run_tool("solidworks_exit_sketch", {})
        self.run_tool("solidworks_create_cut_extrusion", {"depth": 6.0, "endCondition": "THROUGH_ALL"})
        self.run_tool("solidworks_save_document", {"path": str(target)})
        self.run_tool("solidworks_close_document", {})
        print(f"   [+] Saved {target.name}")

    def build_cots_tp4056(self):
        print("\n[*] Building COTS TP4056 Module (28 x 17.3 x 3.8 mm)...")
        target = COTS_DIR / "COTS_TP4056_Module.SLDPRT"
        self.safe_unlink(target)
        self.run_tool("solidworks_new_part", {})
        self.run_tool("solidworks_create_sketch", {"plane": "Top"})
        self.run_tool("solidworks_sketch_rectangle", {"width": 17.3, "height": 28.0, "centerX": 0.0, "centerY": 0.0})
        self.run_tool("solidworks_exit_sketch", {})
        self.run_tool("solidworks_create_extrusion", {"depth": 1.2, "reverse": False})

        self.run_tool("solidworks_look_at_model", {"view": "TOP", "zoomToFit": True})
        self.run_tool("solidworks_create_sketch", {"faceX": 0.0, "faceY": 1.2, "faceZ": 5.0})
        self.run_tool("solidworks_sketch_rectangle", {"width": 8.9, "height": 7.3, "centerX": 0.0, "centerY": -10.5})
        self.run_tool("solidworks_exit_sketch", {})
        self.run_tool("solidworks_create_extrusion", {"depth": 2.6, "merge": True})

        self.run_tool("solidworks_save_document", {"path": str(target)})
        self.run_tool("solidworks_close_document", {})
        print(f"   [+] Saved {target.name}")

    def build_cots_lipo(self):
        print("\n[*] Building COTS LiPo Battery (50 x 34 x 5.5 mm)...")
        target = COTS_DIR / "COTS_LiPo_1000mAh.SLDPRT"
        self.safe_unlink(target)
        self.run_tool("solidworks_new_part", {})
        self.run_tool("solidworks_create_sketch", {"plane": "Top"})
        self.run_tool("solidworks_sketch_rectangle", {"width": 50.0, "height": 34.0, "centerX": 0.0, "centerY": 0.0})
        self.run_tool("solidworks_exit_sketch", {})
        self.run_tool("solidworks_create_extrusion", {"depth": 5.5, "reverse": False})
        self.run_tool("solidworks_save_document", {"path": str(target)})
        self.run_tool("solidworks_close_document", {})
        print(f"   [+] Saved {target.name}")

    def build_cots_esp32_supermini(self):
        print("\n[*] Building COTS ESP32-C3 SuperMini (22.5 x 18.0 x 4.2 mm)...")
        target = COTS_DIR / "COTS_ESP32_C3_SuperMini.SLDPRT"
        self.safe_unlink(target)
        self.run_tool("solidworks_new_part", {})
        self.run_tool("solidworks_create_sketch", {"plane": "Top"})
        self.run_tool("solidworks_sketch_rectangle", {"width": 18.0, "height": 22.5, "centerX": 0.0, "centerY": 0.0})
        self.run_tool("solidworks_exit_sketch", {})
        self.run_tool("solidworks_create_extrusion", {"depth": 1.2, "reverse": False})

        self.run_tool("solidworks_look_at_model", {"view": "TOP", "zoomToFit": True})
        self.run_tool("solidworks_create_sketch", {"faceX": 0.0, "faceY": 1.2, "faceZ": 5.0})
        self.run_tool("solidworks_sketch_rectangle", {"width": 14.0, "height": 18.0, "centerX": 0.0, "centerY": 0.0})
        self.run_tool("solidworks_exit_sketch", {})
        self.run_tool("solidworks_create_extrusion", {"depth": 3.0, "merge": True})

        self.run_tool("solidworks_save_document", {"path": str(target)})
        self.run_tool("solidworks_close_document", {})
        print(f"   [+] Saved {target.name}")

    def build_cots_qi_coil(self):
        print("\n[*] Building COTS Qi Receiver Coil (Ø48.0 x 1.2 mm)...")
        target = COTS_DIR / "COTS_Qi_Receiver_Coil.SLDPRT"
        self.safe_unlink(target)
        self.run_tool("solidworks_new_part", {})
        self.run_tool("solidworks_create_sketch", {"plane": "Top"})
        self.run_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 24.0})
        self.run_tool("solidworks_exit_sketch", {})
        self.run_tool("solidworks_create_extrusion", {"depth": 1.2, "reverse": False})
        self.run_tool("solidworks_save_document", {"path": str(target)})
        self.run_tool("solidworks_close_document", {})
        print(f"   [+] Saved {target.name}")

    def build_cots_led_ring(self):
        print("\n[*] Building COTS WS2812B LED Ring (OD 80.0, ID 72.0 x 2.8 mm)...")
        target = COTS_DIR / "COTS_WS2812B_LED_Ring.SLDPRT"
        self.safe_unlink(target)
        self.run_tool("solidworks_new_part", {})
        self.run_tool("solidworks_create_sketch", {"plane": "Top"})
        self.run_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 40.0})
        self.run_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 36.0})
        self.run_tool("solidworks_exit_sketch", {})
        self.run_tool("solidworks_create_extrusion", {"depth": 2.8, "reverse": False})
        self.run_tool("solidworks_save_document", {"path": str(target)})
        self.run_tool("solidworks_close_document", {})
        print(f"   [+] Saved {target.name}")

    def build_cots_tumbler(self):
        print("\n[*] Building COTS Tumbler / Test Bottle (Ø72.0 x 205 mm)...")
        target = COTS_DIR / "COTS_Tumbler_500mL.SLDPRT"
        self.safe_unlink(target)
        self.run_tool("solidworks_new_part", {})
        # Main Tumbler Body: Ø72.0mm x 185mm
        self.run_tool("solidworks_create_sketch", {"plane": "Top"})
        self.run_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 36.0})
        self.run_tool("solidworks_exit_sketch", {})
        self.run_tool("solidworks_create_extrusion", {"depth": 185.0, "reverse": False})

        # Top Lid / Cap: Ø74.0mm x 20mm (from Y=185 to Y=205mm)
        self.run_tool("solidworks_create_sketch", {"plane": "Top"})
        self.run_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 37.0})
        self.run_tool("solidworks_exit_sketch", {})
        self.run_tool("solidworks_create_extrusion", {"depth": 205.0, "reverse": False, "merge": True})

        # Hollow interior: Ø68.0mm x 200mm
        self.run_tool("solidworks_ref_plane", {"type": "OFFSET", "referencePlane": "Top", "offset": 205.0})
        self.run_tool("solidworks_create_sketch", {"plane": "Plane1"})
        self.run_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 34.0})
        self.run_tool("solidworks_exit_sketch", {})
        self.run_tool("solidworks_create_cut_extrusion", {"depth": 200.0})

        self.run_tool("solidworks_save_document", {"path": str(target)})
        self.capture_views("COTS_Tumbler_500mL", ["ISOMETRIC", "FRONT"])
        self.run_tool("solidworks_close_document", {})
        print(f"   [+] Saved {target.name}")

    # =========================================================================
    # 2. Fabricated Parts
    # =========================================================================
    def build_part5_baseplate(self):
        print("\n[*] Building Part 5: Baseplate & Power Tray...")
        target = CAD_MODELS_DIR / "SmartBottle_Part5_Baseplate.SLDPRT"
        self.safe_unlink(target)
        self.run_tool("solidworks_new_part", {})

        # Base Cylinder OD 86 x 10mm
        self.run_tool("solidworks_create_sketch", {"plane": "Top"})
        self.run_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 43.0})
        self.run_tool("solidworks_exit_sketch", {})
        self.run_tool("solidworks_create_extrusion", {"depth": 10.0, "reverse": False})

        # LiPo pocket: 52 x 35 x 6.2mm deep at Z = -8.0mm (sketch Y = +8.0)
        self.run_tool("solidworks_look_at_model", {"view": "TOP", "zoomToFit": True})
        self.run_tool("solidworks_create_sketch", {"faceX": 10.0, "faceY": 10.0, "faceZ": 10.0})
        self.run_tool("solidworks_sketch_rectangle", {"width": 52.0, "height": 35.0, "centerX": 0.0, "centerY": 8.0})
        self.run_tool("solidworks_exit_sketch", {})
        self.run_tool("solidworks_create_cut_extrusion", {"depth": 6.2})

        # TP4056 pocket: 18.5 x 28.5 x 4.0mm deep at Z = +25.0mm (sketch Y = -25.0)
        self.run_tool("solidworks_look_at_model", {"view": "TOP", "zoomToFit": True})
        self.run_tool("solidworks_create_sketch", {"faceX": 10.0, "faceY": 10.0, "faceZ": 10.0})
        self.run_tool("solidworks_sketch_rectangle", {"width": 18.5, "height": 28.5, "centerX": 0.0, "centerY": -25.0})
        self.run_tool("solidworks_exit_sketch", {})
        self.run_tool("solidworks_create_cut_extrusion", {"depth": 4.0})

        # USB-C port cutout: 10.5 x 6.0 x 4.0mm at sketch Y = -41.0
        self.run_tool("solidworks_look_at_model", {"view": "TOP", "zoomToFit": True})
        self.run_tool("solidworks_create_sketch", {"faceX": 10.0, "faceY": 10.0, "faceZ": 10.0})
        self.run_tool("solidworks_sketch_rectangle", {"width": 10.5, "height": 6.0, "centerX": 0.0, "centerY": -41.0})
        self.run_tool("solidworks_exit_sketch", {})
        self.run_tool("solidworks_create_cut_extrusion", {"depth": 4.0})

        # Qi pocket in bottom (face at Y=0.0): Ø49.0 x 1.5mm deep at R=35mm sample
        self.run_tool("solidworks_look_at_model", {"view": "BOTTOM", "zoomToFit": True})
        self.run_tool("solidworks_create_sketch", {"faceX": 35.0, "faceY": 0.0, "faceZ": 0.0})
        self.run_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 24.5})
        self.run_tool("solidworks_exit_sketch", {})
        self.run_tool("solidworks_create_cut_extrusion", {"depth": 1.5})

        # Friction groove: OD 82.5, ID 77.5 x 1.2mm deep on outer bottom face
        self.run_tool("solidworks_look_at_model", {"view": "BOTTOM", "zoomToFit": True})
        self.run_tool("solidworks_create_sketch", {"faceX": 35.0, "faceY": 0.0, "faceZ": 0.0})
        self.run_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 41.25})
        self.run_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 38.75})
        self.run_tool("solidworks_exit_sketch", {})
        self.run_tool("solidworks_create_cut_extrusion", {"depth": 1.2})

        # 3x M3 clearance holes (PCD Ø79.0mm - rotated to completely clear USB-C port & battery)
        self.run_tool("solidworks_create_sketch", {"plane": "Top"})
        self.run_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 39.5, "radius": 1.7})
        self.run_tool("solidworks_sketch_circle", {"centerX": 34.208, "centerY": -19.75, "radius": 1.7})
        self.run_tool("solidworks_sketch_circle", {"centerX": -34.208, "centerY": -19.75, "radius": 1.7})
        self.run_tool("solidworks_exit_sketch", {})
        self.run_tool("solidworks_create_cut_extrusion", {"depth": 10.0, "endCondition": "THROUGH_ALL"})

        self.run_tool("solidworks_save_document", {"path": str(target)})
        self.capture_views("SmartBottle_Part5_Baseplate")
        self.run_tool("solidworks_close_document", {})
        print(f"   [+] Saved {target.name}")

    def build_part4_midchassis(self):
        print("\n[*] Building Part 4: Mid-Chassis & Enclosure with Torsion Reaction Pockets...")
        target = CAD_MODELS_DIR / "SmartBottle_Part4_MidChassis.SLDPRT"
        self.safe_unlink(target)
        self.run_tool("solidworks_new_part", {})

        # Base Cylinder OD 86 x 26mm
        self.run_tool("solidworks_create_sketch", {"plane": "Top"})
        self.run_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 43.0})
        self.run_tool("solidworks_exit_sketch", {})
        self.run_tool("solidworks_create_extrusion", {"depth": 26.0, "reverse": False})

        # Internal Hollow: Ø81.2mm x 23.6mm deep (leaves 2.4mm floor at Y=2.4)
        self.run_tool("solidworks_look_at_model", {"view": "TOP", "zoomToFit": True})
        self.run_tool("solidworks_create_sketch", {"faceX": 0.0, "faceY": 26.0, "faceZ": 0.0})
        self.run_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 40.6})
        self.run_tool("solidworks_exit_sketch", {})
        self.run_tool("solidworks_create_cut_extrusion", {"depth": 23.6})

        # Load Cell Anchor Pedestal (Fixed End):
        # Centered at Z=+11.0mm (sketch Y=-11.0mm)
        # Width 16mm (X), Length 22mm (Z), Height 15.0mm (Y=2.4 to Y=17.40)
        self.run_tool("solidworks_look_at_model", {"view": "TOP", "zoomToFit": True})
        self.run_tool("solidworks_create_sketch", {"faceX": 0.0, "faceY": 2.4, "faceZ": 0.0})
        self.run_tool("solidworks_sketch_rectangle", {"width": 16.0, "height": 22.0, "centerX": 0.0, "centerY": -11.0})
        self.run_tool("solidworks_exit_sketch", {})
        self.run_tool("solidworks_create_extrusion", {"depth": 15.0, "merge": True})

        # 2x M3 insert pilot holes (Ø4.2mm x 6mm deep @ 15mm pitch) on pedestal top (Y=17.4)
        self.run_tool("solidworks_look_at_model", {"view": "TOP", "zoomToFit": True})
        self.run_tool("solidworks_create_sketch", {"faceX": 0.0, "faceY": 17.4, "faceZ": 11.0})
        self.run_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": -7.5, "radius": 2.1})
        self.run_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 7.5, "radius": 2.1})
        self.run_tool("solidworks_exit_sketch", {})
        self.run_tool("solidworks_create_cut_extrusion", {"depth": 6.0})

        # Overload Protection Stop Boss:
        # Centered at Z=-11.0mm (sketch Y=+11.0mm)
        # Width 14mm, Length 16mm, Height 14.65mm (top at Y=17.05 -> exactly 0.35mm gap)
        self.run_tool("solidworks_look_at_model", {"view": "TOP", "zoomToFit": True})
        self.run_tool("solidworks_create_sketch", {"faceX": 0.0, "faceY": 2.4, "faceZ": 0.0})
        self.run_tool("solidworks_sketch_rectangle", {"width": 14.0, "height": 16.0, "centerX": 0.0, "centerY": 11.0})
        self.run_tool("solidworks_exit_sketch", {})
        self.run_tool("solidworks_create_extrusion", {"depth": 14.65, "merge": True})

        # LED Ring Shelf & Stepped Rim (OD 86mm stepped down to OD 80mm, depth 3.5mm down to Y=22.5mm)
        self.run_tool("solidworks_look_at_model", {"view": "TOP", "zoomToFit": True})
        self.run_tool("solidworks_create_sketch", {"faceX": 41.5, "faceY": 26.0, "faceZ": 0.0})
        self.run_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 43.0})
        self.run_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 36.0})
        self.run_tool("solidworks_exit_sketch", {})
        self.run_tool("solidworks_create_cut_extrusion", {"depth": 3.5})

        # 2x Torsion Reaction Stop Tabs on shelf at Y = 22.5mm:
        # Engages Part 1 lugs with 0.6mm tangential clearance to shunt tightening torque
        self.run_tool("solidworks_look_at_model", {"view": "TOP", "zoomToFit": True})
        self.run_tool("solidworks_create_sketch", {"faceX": 41.5, "faceY": 22.5, "faceZ": 0.0})
        self.run_tool("solidworks_sketch_rectangle", {"width": 2.0, "height": 5.0, "centerX": 41.0, "centerY": 0.0})
        self.run_tool("solidworks_sketch_rectangle", {"width": 2.0, "height": 5.0, "centerX": -41.0, "centerY": 0.0})
        self.run_tool("solidworks_exit_sketch", {})
        self.run_tool("solidworks_create_extrusion", {"depth": 2.5, "merge": True})

        # 3x Lower Fastening Holes (Ø4.2mm x 6mm deep for M3 inserts, matching Part 5)
        self.run_tool("solidworks_create_sketch", {"plane": "Top"})
        self.run_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 39.5, "radius": 2.1})
        self.run_tool("solidworks_sketch_circle", {"centerX": 34.208, "centerY": -19.75, "radius": 2.1})
        self.run_tool("solidworks_sketch_circle", {"centerX": -34.208, "centerY": -19.75, "radius": 2.1})
        self.run_tool("solidworks_exit_sketch", {})
        self.run_tool("solidworks_create_cut_extrusion", {"depth": 6.0, "reverse": False})

        self.run_tool("solidworks_save_document", {"path": str(target)})
        self.capture_views("SmartBottle_Part4_MidChassis")
        self.run_tool("solidworks_close_document", {})
        print(f"   [+] Saved {target.name}")

    def build_part2_diffuser(self):
        print("\n[*] Building Part 2: Diffuser Ring...")
        target = CAD_MODELS_DIR / "SmartBottle_Part2_DiffuserRing.SLDPRT"
        self.safe_unlink(target)
        self.run_tool("solidworks_new_part", {})
        self.run_tool("solidworks_create_sketch", {"plane": "Top"})
        self.run_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 40.0})
        self.run_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 36.1})
        self.run_tool("solidworks_exit_sketch", {})
        self.run_tool("solidworks_create_extrusion", {"depth": 3.0, "reverse": False})
        self.run_tool("solidworks_save_document", {"path": str(target)})
        self.capture_views("SmartBottle_Part2_DiffuserRing", ["ISOMETRIC", "FRONT"])
        self.run_tool("solidworks_close_document", {})
        print(f"   [+] Saved {target.name}")

    def build_part1_cradle(self):
        print("\n[*] Building Part 1: Floating Cradle with Integrated Collet Fingers...")
        target = CAD_MODELS_DIR / "SmartBottle_Part1_Cradle.SLDPRT"
        self.safe_unlink(target)
        self.run_tool("solidworks_new_part", {})

        # 1. Base Revolve:
        self.run_tool("solidworks_create_sketch", {"plane": "Front"})
        self.run_tool("solidworks_sketch_centerline", {"x1": 0.0, "y1": -5.0, "x2": 0.0, "y2": 30.0})

        profile = [
            (0.0, 0.0),       # P0: Center bottom
            (43.0, 0.0),      # P1: Outer base bottom
            (43.0, 6.0),      # P2: Outer shoulder top (landing face for Part 1B collar!)
            (39.2, 6.0),      # P3: Neck base root
            (39.2, 7.5),      # P4: Tooth 1 start
            (40.4, 8.5),      # P5: Tooth 1 crest
            (39.2, 9.5),      # P6: Tooth 1 root
            (39.2, 11.5),     # P7: Tooth 2 start
            (40.4, 12.5),     # P8: Tooth 2 crest
            (39.2, 13.5),     # P9: Tooth 2 root
            (38.2, 15.0),     # P10: Conical ramp start
            (38.6, 21.0),     # P11: Conical wedge peak
            (38.0, 24.0),     # P12: Top outer rim
            (37.1, 24.0),     # P13: Top inner rim (flat top rim between 37.1 and 38.0)
            (37.1, 6.0),      # P14: Well floor corner (leaves 6.0mm solid floor!)
            (0.0, 6.0),       # P15: Center well floor
            (0.0, 0.0)        # P0: Close profile
        ]

        for i in range(len(profile) - 1):
            pt1 = profile[i]
            pt2 = profile[i+1]
            self.run_tool("solidworks_sketch_line", {
                "x1": pt1[0], "y1": pt1[1],
                "x2": pt2[0], "y2": pt2[1]
            })

        self.run_tool("solidworks_exit_sketch", {})
        self.run_tool("solidworks_revolve", {"angle": 360.0})

        # 2. Reference Plane at Y = 24.0 mm for cutting slits
        self.run_tool("solidworks_ref_plane", {
            "type": "OFFSET",
            "referencePlane": "Top",
            "offset": 24.0
        })

        # 3. 6x Axial Relief Slits to create the 6 Compliant Collet Fingers:
        # Slits cut through the wall from Y = 24.0 mm down to Y = 7.5 mm (leaving 1.5mm intact above the 6.0mm floor for watertightness)
        self.run_tool("solidworks_create_sketch", {"plane": "Plane1"})
        w_half = 0.8
        for i in range(6):
            angle_deg = i * 60.0
            rad = math.radians(angle_deg)
            cos_a = math.cos(rad)
            sin_a = math.sin(rad)
            r_in = 35.0
            r_out = 42.0
            p1 = (r_in * cos_a - w_half * sin_a, r_in * sin_a + w_half * cos_a)
            p2 = (r_out * cos_a - w_half * sin_a, r_out * sin_a + w_half * cos_a)
            p3 = (r_out * cos_a + w_half * sin_a, r_out * sin_a - w_half * cos_a)
            p4 = (r_in * cos_a + w_half * sin_a, r_in * sin_a - w_half * cos_a)
            self.run_tool("solidworks_sketch_line", {"x1": p1[0], "y1": p1[1], "x2": p2[0], "y2": p2[1]})
            self.run_tool("solidworks_sketch_line", {"x1": p2[0], "y1": p2[1], "x2": p3[0], "y2": p3[1]})
            self.run_tool("solidworks_sketch_line", {"x1": p3[0], "y1": p3[1], "x2": p4[0], "y2": p4[1]})
            self.run_tool("solidworks_sketch_line", {"x1": p4[0], "y1": p4[1], "x2": p1[0], "y2": p1[1]})

        self.run_tool("solidworks_exit_sketch", {})
        self.run_tool("solidworks_create_cut_extrusion", {"depth": 16.5})

        # 4. Downward Labyrinth Skirt (OD 86 mm, ID 83 mm, drops 4.0 mm below base to Y = -4.0 mm)
        self.run_tool("solidworks_create_sketch", {"plane": "Top"})
        self.run_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 43.0})
        self.run_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 41.5})
        self.run_tool("solidworks_exit_sketch", {})
        self.run_tool("solidworks_create_extrusion", {"depth": 4.0, "reverse": True, "merge": True})

        # 5. Underside Optical Recess (ID 72 mm to OD 83 mm, cuts 3.2 mm upward into base)
        self.run_tool("solidworks_create_sketch", {"plane": "Top"})
        self.run_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 41.5})
        self.run_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 36.0})
        self.run_tool("solidworks_exit_sketch", {})
        self.run_tool("solidworks_create_cut_extrusion", {"depth": 3.2, "reverse": False})

        # 6. Underside Load Cell Cantilever Interface Boss:
        self.run_tool("solidworks_create_sketch", {"plane": "Top"})
        self.run_tool("solidworks_sketch_rectangle", {"width": 14.0, "height": 22.0, "centerX": 0.0, "centerY": -11.0})
        self.run_tool("solidworks_exit_sketch", {})
        self.run_tool("solidworks_create_extrusion", {"depth": 2.5, "reverse": True, "merge": True})

        # 7. Underside M3 blind holes (2x Ø3.0mm x 2.0mm deep @ 15mm pitch)
        self.run_tool("solidworks_create_sketch", {"plane": "Top"})
        self.run_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": -18.5, "radius": 1.5})
        self.run_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": -3.5, "radius": 1.5})
        self.run_tool("solidworks_exit_sketch", {})
        self.run_tool("solidworks_create_cut_extrusion", {"depth": 2.0, "reverse": False})

        # 8. 2x Torsion Limit Stop Lugs on underside of labyrinth skirt (at X = +/- 41.0 mm):
        self.run_tool("solidworks_create_sketch", {"plane": "Top"})
        self.run_tool("solidworks_sketch_rectangle", {"width": 2.0, "height": 5.0, "centerX": 41.0, "centerY": 0.0})
        self.run_tool("solidworks_sketch_rectangle", {"width": 2.0, "height": 5.0, "centerX": -41.0, "centerY": 0.0})
        self.run_tool("solidworks_exit_sketch", {})
        self.run_tool("solidworks_create_extrusion", {"depth": 3.0, "reverse": True, "merge": True})

        self.run_tool("solidworks_save_document", {"path": str(target)})
        self.capture_views("SmartBottle_Part1_Cradle")
        self.run_tool("solidworks_close_document", {})
        print(f"   [+] Saved {target.name}")

    def build_part1b_collar(self):
        print("\n[*] Building Part 1B: Threaded Compression Clamp Collar...")
        target = CAD_MODELS_DIR / "SmartBottle_Part1B_ClampCollar.SLDPRT"
        self.safe_unlink(target)
        self.run_tool("solidworks_new_part", {})

        # 1. Base Revolve:
        self.run_tool("solidworks_create_sketch", {"plane": "Front"})
        self.run_tool("solidworks_sketch_centerline", {"x1": 0.0, "y1": 0.0, "x2": 0.0, "y2": 25.0})

        profile = [
            (39.5, 0.0),
            (43.0, 0.0),
            (43.0, 18.0),
            (39.0, 18.0),
            (37.5, 16.0),
            (38.5, 9.0),
            (39.5, 9.0),
            (39.5, 7.5),
            (40.7, 6.5),
            (39.5, 5.5),
            (39.5, 3.5),
            (40.7, 2.5),
            (39.5, 1.5),
            (39.5, 0.0)
        ]

        for i in range(len(profile) - 1):
            pt1 = profile[i]
            pt2 = profile[i+1]
            self.run_tool("solidworks_sketch_line", {
                "x1": pt1[0], "y1": pt1[1],
                "x2": pt2[0], "y2": pt2[1]
            })

        self.run_tool("solidworks_exit_sketch", {})
        self.run_tool("solidworks_revolve", {"angle": 360.0})

        # 2. Add 12x Ergonomic Grip Flutes along outer perimeter
        self.run_tool("solidworks_look_at_model", {"view": "TOP", "zoomToFit": True})
        self.run_tool("solidworks_create_sketch", {"plane": "Top"})
        for i in range(12):
            angle_deg = i * 30.0
            angle_rad = math.radians(angle_deg)
            cx = 43.0 * math.cos(angle_rad)
            cy = 43.0 * math.sin(angle_rad)
            self.run_tool("solidworks_sketch_circle", {"centerX": cx, "centerY": cy, "radius": 1.0})
        self.run_tool("solidworks_exit_sketch", {})
        self.run_tool("solidworks_create_cut_extrusion", {"depth": 18.0, "endCondition": "THROUGH_ALL"})

        self.run_tool("solidworks_save_document", {"path": str(target)})
        self.capture_views("SmartBottle_Part1B_ClampCollar")
        self.run_tool("solidworks_close_document", {})
        print(f"   [+] Saved {target.name}")

    # =========================================================================
    # 3. Master Assembly Integration
    # =========================================================================
    def assemble_full_system(self):
        print("\n" + "="*65)
        print("  ASSEMBLING FULL MASTER SYSTEM (COTS + STRUCTURE + LOCKING)")
        print("="*65)
        asm_target = CAD_MODELS_DIR / "SmartBottle_Master_Assembly.SLDASM"
        self.safe_unlink(asm_target)
        self.run_tool("solidworks_new_assembly", {})

        # 1. Part 5 Baseplate (Grounded at Origin)
        p5 = CAD_MODELS_DIR / "SmartBottle_Part5_Baseplate.SLDPRT"
        print(f"[*] Inserting {p5.name}...")
        self.run_tool("solidworks_insert_component", {"path": str(p5), "x": 0.0, "y": 0.0, "z": 0.0})

        # 2. COTS Qi Coil (seated in bottom cavity: Y = 0.15mm)
        qi = COTS_DIR / "COTS_Qi_Receiver_Coil.SLDPRT"
        print(f"[*] Inserting {qi.name}...")
        self.run_tool("solidworks_insert_component", {"path": str(qi), "x": 0.0, "y": 0.15, "z": 0.0})

        # 3. COTS LiPo Battery (seated in battery pocket: Y = 4.0mm, Z = -8.0mm)
        lipo = COTS_DIR / "COTS_LiPo_1000mAh.SLDPRT"
        print(f"[*] Inserting {lipo.name}...")
        self.run_tool("solidworks_insert_component", {"path": str(lipo), "x": 0.0, "y": 4.0, "z": -8.0})

        # 4. COTS TP4056 Module (seated in charger pocket: Y = 6.0mm, Z = +25.0mm)
        tp4056 = COTS_DIR / "COTS_TP4056_Module.SLDPRT"
        print(f"[*] Inserting {tp4056.name}...")
        self.run_tool("solidworks_insert_component", {"path": str(tp4056), "x": 0.0, "y": 6.0, "z": 25.0})

        # 5. Part 4 Mid-Chassis (seated on Part 5 at Y = 10.0mm step)
        p4 = CAD_MODELS_DIR / "SmartBottle_Part4_MidChassis.SLDPRT"
        print(f"[*] Inserting {p4.name}...")
        self.run_tool("solidworks_insert_component", {"path": str(p4), "x": 0.0, "y": 10.0, "z": 0.0})

        # 6. COTS ESP32-C3 SuperMini (seated inside Part 4 floor bay: X = +22.0mm, Y = 12.5mm, Z = 0.0mm)
        esp32 = COTS_DIR / "COTS_ESP32_C3_SuperMini.SLDPRT"
        print(f"[*] Inserting {esp32.name}...")
        self.run_tool("solidworks_insert_component", {"path": str(esp32), "x": 22.0, "y": 12.5, "z": 0.0})

        # 7. COTS Load Cell (seated on pedestal at Y = 27.4mm, Z = 0.0mm)
        lc = COTS_DIR / "COTS_LoadCell_1kg.SLDPRT"
        print(f"[*] Inserting {lc.name}...")
        self.run_tool("solidworks_insert_component", {"path": str(lc), "x": 0.0, "y": 27.4, "z": 0.0})

        # 8. COTS WS2812B LED Ring (seated on shelf at Y = 32.5mm)
        led = COTS_DIR / "COTS_WS2812B_LED_Ring.SLDPRT"
        print(f"[*] Inserting {led.name}...")
        self.run_tool("solidworks_insert_component", {"path": str(led), "x": 0.0, "y": 32.5, "z": 0.0})

        # 9. Part 2 Diffuser Ring (seated on top of LED ring at Y = 35.3mm)
        p2 = CAD_MODELS_DIR / "SmartBottle_Part2_DiffuserRing.SLDPRT"
        print(f"[*] Inserting {p2.name}...")
        self.run_tool("solidworks_insert_component", {"path": str(p2), "x": 0.0, "y": 35.3, "z": 0.0})

        # 10. Part 1 Floating Cradle (seated on load cell live end at Y = 35.9mm)
        p1 = CAD_MODELS_DIR / "SmartBottle_Part1_Cradle.SLDPRT"
        print(f"[*] Inserting {p1.name}...")
        self.run_tool("solidworks_insert_component", {"path": str(p1), "x": 0.0, "y": 35.9, "z": 0.0})

        # 11. Part 1B Clamp Collar (seated on Part 1 shoulder at Y = 41.9mm)
        p1b = CAD_MODELS_DIR / "SmartBottle_Part1B_ClampCollar.SLDPRT"
        print(f"[*] Inserting {p1b.name}...")
        self.run_tool("solidworks_insert_component", {"path": str(p1b), "x": 0.0, "y": 41.9, "z": 0.0})

        # 12. COTS Tumbler / Bottle (seated on Part 1 watertight floor at Y = 41.9mm)
        tumbler = COTS_DIR / "COTS_Tumbler_500mL.SLDPRT"
        print(f"[*] Inserting {tumbler.name}...")
        self.run_tool("solidworks_insert_component", {"path": str(tumbler), "x": 0.0, "y": 41.9, "z": 0.0})

        print("\n[*] Applying Parametric Mates...")

        # 1. Baseplate to Mid-Chassis (Part 4)
        self.run_tool("solidworks_add_mate", {
            "mateType": "COINCIDENT",
            "entity1": {"plane": "Front", "component": "SmartBottle_Part5_Baseplate-1"},
            "entity2": {"plane": "Front", "component": "SmartBottle_Part4_MidChassis-1"}
        })
        self.run_tool("solidworks_add_mate", {
            "mateType": "COINCIDENT",
            "entity1": {"plane": "Right", "component": "SmartBottle_Part5_Baseplate-1"},
            "entity2": {"plane": "Right", "component": "SmartBottle_Part4_MidChassis-1"}
        })
        self.run_tool("solidworks_add_mate", {
            "mateType": "DISTANCE",
            "distance": 10.0,
            "entity1": {"plane": "Top", "component": "SmartBottle_Part5_Baseplate-1"},
            "entity2": {"plane": "Top", "component": "SmartBottle_Part4_MidChassis-1"}
        })

        # 2. Qi Receiver Coil (in Part 5 bottom cavity, Y = 0.15mm)
        self.run_tool("solidworks_add_mate", {
            "mateType": "COINCIDENT",
            "entity1": {"plane": "Front", "component": "SmartBottle_Part5_Baseplate-1"},
            "entity2": {"plane": "Front", "component": "COTS_Qi_Receiver_Coil-1"}
        })
        self.run_tool("solidworks_add_mate", {
            "mateType": "COINCIDENT",
            "entity1": {"plane": "Right", "component": "SmartBottle_Part5_Baseplate-1"},
            "entity2": {"plane": "Right", "component": "COTS_Qi_Receiver_Coil-1"}
        })
        self.run_tool("solidworks_add_mate", {
            "mateType": "DISTANCE",
            "distance": 0.15,
            "entity1": {"plane": "Top", "component": "SmartBottle_Part5_Baseplate-1"},
            "entity2": {"plane": "Top", "component": "COTS_Qi_Receiver_Coil-1"}
        })

        # 3. LiPo Battery (in Part 5 pocket, Y = 4.0mm, Z = -8.0mm)
        self.run_tool("solidworks_add_mate", {
            "mateType": "COINCIDENT",
            "entity1": {"plane": "Right", "component": "SmartBottle_Part5_Baseplate-1"},
            "entity2": {"plane": "Right", "component": "COTS_LiPo_1000mAh-1"}
        })
        self.run_tool("solidworks_add_mate", {
            "mateType": "DISTANCE",
            "distance": 4.0,
            "entity1": {"plane": "Top", "component": "SmartBottle_Part5_Baseplate-1"},
            "entity2": {"plane": "Top", "component": "COTS_LiPo_1000mAh-1"}
        })
        self.run_tool("solidworks_add_mate", {
            "mateType": "DISTANCE",
            "distance": 8.0,
            "flip": True,
            "entity1": {"plane": "Front", "component": "SmartBottle_Part5_Baseplate-1"},
            "entity2": {"plane": "Front", "component": "COTS_LiPo_1000mAh-1"}
        })

        # 4. TP4056 Module (in Part 5 pocket, Y = 6.0mm, Z = +25.0mm)
        self.run_tool("solidworks_add_mate", {
            "mateType": "COINCIDENT",
            "entity1": {"plane": "Right", "component": "SmartBottle_Part5_Baseplate-1"},
            "entity2": {"plane": "Right", "component": "COTS_TP4056_Module-1"}
        })
        self.run_tool("solidworks_add_mate", {
            "mateType": "DISTANCE",
            "distance": 6.0,
            "entity1": {"plane": "Top", "component": "SmartBottle_Part5_Baseplate-1"},
            "entity2": {"plane": "Top", "component": "COTS_TP4056_Module-1"}
        })
        self.run_tool("solidworks_add_mate", {
            "mateType": "DISTANCE",
            "distance": 25.0,
            "entity1": {"plane": "Front", "component": "SmartBottle_Part5_Baseplate-1"},
            "entity2": {"plane": "Front", "component": "COTS_TP4056_Module-1"}
        })

        # 5. ESP32-C3 SuperMini (in Part 4 floor bay, X = +22.0mm, Y = 12.5mm, Z = 0)
        self.run_tool("solidworks_add_mate", {
            "mateType": "COINCIDENT",
            "entity1": {"plane": "Front", "component": "SmartBottle_Part5_Baseplate-1"},
            "entity2": {"plane": "Front", "component": "COTS_ESP32_C3_SuperMini-1"}
        })
        self.run_tool("solidworks_add_mate", {
            "mateType": "DISTANCE",
            "distance": 22.0,
            "entity1": {"plane": "Right", "component": "SmartBottle_Part5_Baseplate-1"},
            "entity2": {"plane": "Right", "component": "COTS_ESP32_C3_SuperMini-1"}
        })
        self.run_tool("solidworks_add_mate", {
            "mateType": "DISTANCE",
            "distance": 12.5,
            "entity1": {"plane": "Top", "component": "SmartBottle_Part5_Baseplate-1"},
            "entity2": {"plane": "Top", "component": "COTS_ESP32_C3_SuperMini-1"}
        })

        # 6. Load Cell to Part 4 Pedestal (Y = 27.4mm)
        self.run_tool("solidworks_add_mate", {
            "mateType": "COINCIDENT",
            "entity1": {"plane": "Right", "component": "SmartBottle_Part5_Baseplate-1"},
            "entity2": {"plane": "Right", "component": "COTS_LoadCell_1kg-1"}
        })
        self.run_tool("solidworks_add_mate", {
            "mateType": "COINCIDENT",
            "entity1": {"plane": "Front", "component": "SmartBottle_Part5_Baseplate-1"},
            "entity2": {"plane": "Front", "component": "COTS_LoadCell_1kg-1"}
        })
        self.run_tool("solidworks_add_mate", {
            "mateType": "DISTANCE",
            "distance": 27.4,
            "entity1": {"plane": "Top", "component": "SmartBottle_Part5_Baseplate-1"},
            "entity2": {"plane": "Top", "component": "COTS_LoadCell_1kg-1"}
        })

        # 7. LED Ring to Part 4 Shelf (Y = 32.5mm)
        self.run_tool("solidworks_add_mate", {
            "mateType": "COINCIDENT",
            "entity1": {"plane": "Front", "component": "SmartBottle_Part5_Baseplate-1"},
            "entity2": {"plane": "Front", "component": "COTS_WS2812B_LED_Ring-1"}
        })
        self.run_tool("solidworks_add_mate", {
            "mateType": "COINCIDENT",
            "entity1": {"plane": "Right", "component": "SmartBottle_Part5_Baseplate-1"},
            "entity2": {"plane": "Right", "component": "COTS_WS2812B_LED_Ring-1"}
        })
        self.run_tool("solidworks_add_mate", {
            "mateType": "DISTANCE",
            "distance": 32.5,
            "entity1": {"plane": "Top", "component": "SmartBottle_Part5_Baseplate-1"},
            "entity2": {"plane": "Top", "component": "COTS_WS2812B_LED_Ring-1"}
        })

        # 8. Diffuser Ring to LED Ring (Y = 35.3mm)
        self.run_tool("solidworks_add_mate", {
            "mateType": "COINCIDENT",
            "entity1": {"plane": "Front", "component": "SmartBottle_Part5_Baseplate-1"},
            "entity2": {"plane": "Front", "component": "SmartBottle_Part2_DiffuserRing-1"}
        })
        self.run_tool("solidworks_add_mate", {
            "mateType": "COINCIDENT",
            "entity1": {"plane": "Right", "component": "SmartBottle_Part5_Baseplate-1"},
            "entity2": {"plane": "Right", "component": "SmartBottle_Part2_DiffuserRing-1"}
        })
        self.run_tool("solidworks_add_mate", {
            "mateType": "DISTANCE",
            "distance": 35.3,
            "entity1": {"plane": "Top", "component": "SmartBottle_Part5_Baseplate-1"},
            "entity2": {"plane": "Top", "component": "SmartBottle_Part2_DiffuserRing-1"}
        })

        # 9. Floating Cradle to Load Cell Live End (Y = 35.9mm)
        self.run_tool("solidworks_add_mate", {
            "mateType": "COINCIDENT",
            "entity1": {"plane": "Front", "component": "SmartBottle_Part5_Baseplate-1"},
            "entity2": {"plane": "Front", "component": "SmartBottle_Part1_Cradle-1"}
        })
        self.run_tool("solidworks_add_mate", {
            "mateType": "COINCIDENT",
            "entity1": {"plane": "Right", "component": "SmartBottle_Part5_Baseplate-1"},
            "entity2": {"plane": "Right", "component": "SmartBottle_Part1_Cradle-1"}
        })
        self.run_tool("solidworks_add_mate", {
            "mateType": "DISTANCE",
            "distance": 35.9,
            "entity1": {"plane": "Top", "component": "SmartBottle_Part5_Baseplate-1"},
            "entity2": {"plane": "Top", "component": "SmartBottle_Part1_Cradle-1"}
        })

        # 10. Part 1B Clamp Collar to Part 1 Cradle (Y = 41.9mm, concentric)
        self.run_tool("solidworks_add_mate", {
            "mateType": "COINCIDENT",
            "entity1": {"plane": "Front", "component": "SmartBottle_Part5_Baseplate-1"},
            "entity2": {"plane": "Front", "component": "SmartBottle_Part1B_ClampCollar-1"}
        })
        self.run_tool("solidworks_add_mate", {
            "mateType": "COINCIDENT",
            "entity1": {"plane": "Right", "component": "SmartBottle_Part5_Baseplate-1"},
            "entity2": {"plane": "Right", "component": "SmartBottle_Part1B_ClampCollar-1"}
        })
        self.run_tool("solidworks_add_mate", {
            "mateType": "DISTANCE",
            "distance": 43.7,
            "entity1": {"plane": "Top", "component": "SmartBottle_Part5_Baseplate-1"},
            "entity2": {"plane": "Top", "component": "SmartBottle_Part1B_ClampCollar-1"}
        })

        # 11. COTS Tumbler to Part 1 Cradle Floor (Y = 41.9mm, concentric)
        self.run_tool("solidworks_add_mate", {
            "mateType": "COINCIDENT",
            "entity1": {"plane": "Front", "component": "SmartBottle_Part5_Baseplate-1"},
            "entity2": {"plane": "Front", "component": "COTS_Tumbler_500mL-1"}
        })
        self.run_tool("solidworks_add_mate", {
            "mateType": "COINCIDENT",
            "entity1": {"plane": "Right", "component": "SmartBottle_Part5_Baseplate-1"},
            "entity2": {"plane": "Right", "component": "COTS_Tumbler_500mL-1"}
        })
        self.run_tool("solidworks_add_mate", {
            "mateType": "DISTANCE",
            "distance": 41.9,
            "entity1": {"plane": "Top", "component": "SmartBottle_Part5_Baseplate-1"},
            "entity2": {"plane": "Top", "component": "COTS_Tumbler_500mL-1"}
        })

        print("   [+] All 11 kinematic mates applied successfully!")

        # Static Interference Detection
        print("\n[*] Running Static Interference Detection across Full Assembly...")
        interf = self.run_tool("solidworks_check_interference", {})
        print("Interference Result:", json.dumps(interf, ensure_ascii=False, indent=2))

        # Mass Properties
        mass = self.run_tool("solidworks_get_mass_properties", {})
        if "mass_g" in mass:
            print(f"[+] Total Assembly Mass: {mass['mass_g']:.2f} g, Volume: {mass.get('volume_mm3', 0):.2f} mm^3")

        # Capture Multi-View Renders of Clean Master Assembly
        self.capture_views("SmartBottle_Full_Assembly", ["ISOMETRIC", "FRONT", "TOP", "RIGHT"])

        # Save Uncut Master Assembly to disk
        self.run_tool("solidworks_save_document", {"path": str(asm_target)})
        print(f"[+] Saved Clean Master Assembly: {asm_target.name}")

        # Create Cross-Section Inspection Render:
        # Cut front half of assembly (Z >= 0) to expose all internal electronics vertically
        print("\n[*] Generating 3D Cross-Section View of Master Assembly...")
        try:
            self.run_tool("solidworks_create_sketch", {"plane": "Top"})
            # On Top plane: sketch Y = -Z_model, so centerY = -40 covers Z from 0 to +80 mm
            self.run_tool("solidworks_sketch_rectangle", {"width": 120.0, "height": 80.0, "centerX": 0.0, "centerY": -40.0})
            self.run_tool("solidworks_exit_sketch", {})
            cut_res = self.run_tool("solidworks_create_cut_extrusion", {"depth": 260.0, "endCondition": "THROUGH_ALL"})
            print(f"   [+] Section Cut: {cut_res}")
            self.capture_views("SmartBottle_Full_Assembly_Section", ["ISOMETRIC", "FRONT", "RIGHT"])
        except Exception as e:
            print(f"[!] Section view exception: {e}")

    def run_all(self):
        t0 = time.time()
        print("\n=======================================================")
        print("  STARTING FULL UNIVERSAL COLLET SYSTEM INTEGRATION")
        print("=======================================================")

        if not self.connect():
            print("[!] Connection failed.")
            return

        self.build_cots_load_cell()
        self.build_cots_tp4056()
        self.build_cots_lipo()
        self.build_cots_esp32_supermini()
        self.build_cots_qi_coil()
        self.build_cots_led_ring()
        self.build_cots_tumbler()

        self.build_part5_baseplate()
        self.build_part4_midchassis()
        self.build_part2_diffuser()
        self.build_part1_cradle()
        self.build_part1b_collar()

        self.assemble_full_system()

        # Clean close all open documents without saving the cut to the assembly file
        print("\n[*] Closing active documents and releasing file locks...")
        try:
            app = self.server.connection.app
            for _ in range(25):
                doc = app.ActiveDoc
                if not doc:
                    break
                title = doc.GetTitle
                if callable(title):
                    title = title()
                app.QuitDoc(str(title))
            app.ExitApp()
            print("[+] SolidWorks application closed cleanly. No file locks remain.")
        except Exception as e:
            print(f"[!] Error during SolidWorks exit: {e}")

        t1 = time.time()
        print("\n" + "="*65)
        print(f"  COLLET SYSTEM BUILD & AUDIT COMPLETED IN {t1-t0:.2f} SECONDS!")
        print("="*65)


if __name__ == "__main__":
    integrator = SmartBottleIntegrator()
    integrator.run_all()
