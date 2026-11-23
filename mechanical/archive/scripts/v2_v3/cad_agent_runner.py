#!/usr/bin/env python3
"""
cad_agent_runner.py — SolidWorks MCP CAD Automation & Local Agent Runner
======================================================================
Automates the creation, inspection, and verification of SmartBottle parts
in SOLIDWORKS 2025 using the SolidWorks MCP COM API suite.
Can run automated deterministic recipes or delegate reasoning to local LLMs (Qwen 3.8 27B / Llama 3.2).
"""

import sys
import os
import json
import time
from pathlib import Path

# Add SolidWorks MCP application to Python path
SW_MCP_APP = r"C:\Users\poulv\AppData\Local\SolidWorksMCP\app"
if SW_MCP_APP not in sys.path:
    sys.path.append(SW_MCP_APP)

from server import SolidWorksMCPServer

# Add local AI worker bridge
LOCAL_WORKER_SCRIPT = r"C:\Users\poulv\.gemini\config\plugins\local-ai-bridge\skills\local-ai-worker\scripts"
if LOCAL_WORKER_SCRIPT not in sys.path:
    sys.path.append(LOCAL_WORKER_SCRIPT)

try:
    import local_worker
except ImportError:
    local_worker = None

# Workspace CAD directory
CAD_MODELS_DIR = Path(r"C:\Sunshine\Semestre\5. semester (Efteraar 2026 - SKKU)\EQI2008 Engineering Design\03 Projekter & Eget Arbejde\SmartBottle\mechanical\cad_models")
COTS_DIR = CAD_MODELS_DIR / "cots"
EXPORTS_DIR = CAD_MODELS_DIR / "exports"

CAD_MODELS_DIR.mkdir(parents=True, exist_ok=True)
COTS_DIR.mkdir(parents=True, exist_ok=True)
EXPORTS_DIR.mkdir(parents=True, exist_ok=True)


class CADAgentRunner:
    """Manages SolidWorks COM connection and executes CAD feature pipelines."""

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

    def execute_tool(self, tool_name: str, args: dict) -> dict:
        """Execute a single SolidWorks MCP tool and return parsed JSON result."""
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

    def execute_pipeline(self, steps: list[dict], stop_on_error: bool = True) -> list[dict]:
        """Execute an ordered sequence of CAD actions."""
        results = []
        for i, step in enumerate(steps):
            name = step.get("tool")
            args = step.get("args", {})
            desc = step.get("desc", f"Step {i+1}: {name}")
            print(f"\n--> {desc}...")
            res = self.execute_tool(name, args)
            results.append({"step": i+1, "tool": name, "result": res})
            
            if "error" in res or (isinstance(res.get("result"), str) and "Error" in res.get("result")):
                print(f"[!] FAILED: {res}")
                if stop_on_error:
                    print("[!] Stopping pipeline due to error.")
                    break
            else:
                summary = res.get("result", str(res))
                print(f"    [OK] {summary}")
        return results

    def inspect_and_export(self, part_path: Path, capture_viewport: bool = True) -> dict:
        """Inspects mass properties, exports screenshot, and neutral formats."""
        info = {}
        # 1. Mass properties
        mass_res = self.execute_tool("solidworks_get_mass_properties", {})
        info["mass_properties"] = mass_res
        if "mass_g" in mass_res:
            print(f"\n[+] Mass Properties: {mass_res['mass_g']:.2f} g, Volume: {mass_res.get('volume_mm3', 0):.2f} mm^3")

        # 2. Viewport screenshot
        if capture_viewport:
            img_path = EXPORTS_DIR / f"{part_path.stem}_isometric.png"
            view_res = self.execute_tool("solidworks_look_at_model", {
                "view": "ISOMETRIC",
                "zoomToFit": True,
                "saveImage": True,
                "imagePath": str(img_path)
            })
            info["viewport_image"] = str(img_path)
            print(f"[+] Viewport screenshot saved to: {img_path}")

        return info


# ---------------------------------------------------------------------------
# COTS Bounding Geometries Generator
# ---------------------------------------------------------------------------
def build_cots_bounding_models(runner: CADAgentRunner):
    """Generates standard COTS envelope parts for master assembly integration."""
    print("\n=======================================================")
    print("  GENERATING COTS BOUNDING COMPONENT LIBRARY")
    print("=======================================================")
    
    # 1. 1kg Aluminum Load Cell (47 x 12 x 6 mm)
    load_cell_path = COTS_DIR / "COTS_LoadCell_1kg.SLDPRT"
    print(f"\n[*] Building COTS Load Cell: {load_cell_path.name}")
    runner.execute_pipeline([
        {"tool": "solidworks_new_part", "args": {}, "desc": "New part"},
        {"tool": "solidworks_create_sketch", "args": {"plane": "Top"}, "desc": "Base sketch"},
        {"tool": "solidworks_sketch_rectangle", "args": {"width": 47.0, "height": 12.0, "centerX": 0.0, "centerY": 0.0}, "desc": "Body 47x12mm"},
        {"tool": "solidworks_exit_sketch", "args": {}, "desc": "Exit sketch"},
        {"tool": "solidworks_create_extrusion", "args": {"depth": 6.0, "reverse": False}, "desc": "Extrude 6mm"},
        {"tool": "solidworks_save_document", "args": {"path": str(load_cell_path)}, "desc": "Save part"}
    ])
    runner.inspect_and_export(load_cell_path)

    # 2. ESP32-C3 SuperMini (22.5 x 18.0 x 4.5 mm)
    esp32_path = COTS_DIR / "COTS_ESP32_C3_SuperMini.SLDPRT"
    print(f"\n[*] Building COTS ESP32-C3 SuperMini: {esp32_path.name}")
    runner.execute_pipeline([
        {"tool": "solidworks_new_part", "args": {}, "desc": "New part"},
        {"tool": "solidworks_create_sketch", "args": {"plane": "Top"}, "desc": "Base sketch"},
        {"tool": "solidworks_sketch_rectangle", "args": {"width": 22.5, "height": 18.0, "centerX": 0.0, "centerY": 0.0}, "desc": "PCB 22.5x18mm"},
        {"tool": "solidworks_exit_sketch", "args": {}, "desc": "Exit sketch"},
        {"tool": "solidworks_create_extrusion", "args": {"depth": 4.5, "reverse": False}, "desc": "Extrude 4.5mm"},
        {"tool": "solidworks_save_document", "args": {"path": str(esp32_path)}, "desc": "Save part"}
    ])
    runner.inspect_and_export(esp32_path)

    # 3. WS2812B 24-LED Ring (OD 86mm, ID 72mm x 2.8mm)
    led_ring_path = COTS_DIR / "COTS_WS2812B_LED_Ring.SLDPRT"
    print(f"\n[*] Building COTS WS2812B LED Ring: {led_ring_path.name}")
    runner.execute_pipeline([
        {"tool": "solidworks_new_part", "args": {}, "desc": "New part"},
        {"tool": "solidworks_create_sketch", "args": {"plane": "Top"}, "desc": "Base sketch"},
        {"tool": "solidworks_sketch_circle", "args": {"centerX": 0.0, "centerY": 0.0, "radius": 43.0}, "desc": "Outer circle Ø86mm"},
        {"tool": "solidworks_sketch_circle", "args": {"centerX": 0.0, "centerY": 0.0, "radius": 36.0}, "desc": "Inner circle Ø72mm"},
        {"tool": "solidworks_exit_sketch", "args": {}, "desc": "Exit sketch"},
        {"tool": "solidworks_create_extrusion", "args": {"depth": 2.8, "reverse": False}, "desc": "Extrude 2.8mm ring"},
        {"tool": "solidworks_save_document", "args": {"path": str(led_ring_path)}, "desc": "Save part"}
    ])
    runner.inspect_and_export(led_ring_path)

    # 4. TP4056 USB-C Charge Module (18.0 x 22.0 x 4.0 mm)
    tp4056_path = COTS_DIR / "COTS_TP4056_Module.SLDPRT"
    print(f"\n[*] Building COTS TP4056 Module: {tp4056_path.name}")
    runner.execute_pipeline([
        {"tool": "solidworks_new_part", "args": {}, "desc": "New part"},
        {"tool": "solidworks_create_sketch", "args": {"plane": "Top"}, "desc": "Base sketch"},
        {"tool": "solidworks_sketch_rectangle", "args": {"width": 18.0, "height": 22.0, "centerX": 0.0, "centerY": 0.0}, "desc": "PCB 18x22mm"},
        {"tool": "solidworks_exit_sketch", "args": {}, "desc": "Exit sketch"},
        {"tool": "solidworks_create_extrusion", "args": {"depth": 4.0, "reverse": False}, "desc": "Extrude 4.0mm"},
        {"tool": "solidworks_save_document", "args": {"path": str(tp4056_path)}, "desc": "Save part"}
    ])
    runner.inspect_and_export(tp4056_path)

    # 5. 1000mAh LiPo Pouch Cell (50.0 x 34.0 x 6.0 mm)
    lipo_path = COTS_DIR / "COTS_LiPo_1000mAh.SLDPRT"
    print(f"\n[*] Building COTS LiPo Pouch Cell: {lipo_path.name}")
    runner.execute_pipeline([
        {"tool": "solidworks_new_part", "args": {}, "desc": "New part"},
        {"tool": "solidworks_create_sketch", "args": {"plane": "Top"}, "desc": "Base sketch"},
        {"tool": "solidworks_sketch_rectangle", "args": {"width": 50.0, "height": 34.0, "centerX": 0.0, "centerY": 0.0}, "desc": "Battery body 50x34mm"},
        {"tool": "solidworks_exit_sketch", "args": {}, "desc": "Exit sketch"},
        {"tool": "solidworks_create_extrusion", "args": {"depth": 6.0, "reverse": False}, "desc": "Extrude 6.0mm"},
        {"tool": "solidworks_save_document", "args": {"path": str(lipo_path)}, "desc": "Save part"}
    ])
    runner.inspect_and_export(lipo_path)

    # 6. Qi Inductive Receiver Coil (Ø40.0 x 1.2 mm)
    qi_coil_path = COTS_DIR / "COTS_Qi_Receiver_Coil.SLDPRT"
    print(f"\n[*] Building COTS Qi Receiver Coil: {qi_coil_path.name}")
    runner.execute_pipeline([
        {"tool": "solidworks_new_part", "args": {}, "desc": "New part"},
        {"tool": "solidworks_create_sketch", "args": {"plane": "Top"}, "desc": "Base sketch"},
        {"tool": "solidworks_sketch_circle", "args": {"centerX": 0.0, "centerY": 0.0, "radius": 20.0}, "desc": "Disc Ø40mm"},
        {"tool": "solidworks_exit_sketch", "args": {}, "desc": "Exit sketch"},
        {"tool": "solidworks_create_extrusion", "args": {"depth": 1.2, "reverse": False}, "desc": "Extrude 1.2mm"},
        {"tool": "solidworks_save_document", "args": {"path": str(qi_coil_path)}, "desc": "Save part"}
    ])
    runner.inspect_and_export(qi_coil_path)

    print("\n[+] COTS Component Library build completed!")


if __name__ == "__main__":
    runner = CADAgentRunner()
    if runner.connect():
        build_cots_bounding_models(runner)
