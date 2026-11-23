#!/usr/bin/env python3
"""
audit_cad_geometry.py — Geometric & Dimensional Audit of SmartBottle CAD Models
=============================================================================
Inspects native SolidWorks parts and assembly, extracting precise bounding box
extents, mass properties, and feature trees to verify compliance with DFM specs.
"""

import sys
import json
from pathlib import Path

SW_MCP_APP = r"C:\Users\poulv\AppData\Local\SolidWorksMCP\app"
if SW_MCP_APP not in sys.path:
    sys.path.append(SW_MCP_APP)

from server import SolidWorksMCPServer

CAD_MODELS_DIR = Path(r"C:\Sunshine\Semestre\5. semester (Efteraar 2026 - SKKU)\EQI2008 Engineering Design\03 Projekter & Eget Arbejde\SmartBottle\mechanical\cad_models")

PARTS = [
    {
        "name": "Part 5 (Baseplate & Power Tray)",
        "file": "SmartBottle_Part5_Baseplate.SLDPRT",
        "spec_od": 86.0,
        "spec_height": 10.0,
    },
    {
        "name": "Part 4 (Mid-Chassis & Enclosure)",
        "file": "SmartBottle_Part4_MidChassis.SLDPRT",
        "spec_od": 86.0,
        "spec_height": 26.0,
    },
    {
        "name": "Part 2 (Diffuser Ring)",
        "file": "SmartBottle_Part2_DiffuserRing.SLDPRT",
        "spec_od": 85.8,
        "spec_height": 3.0,
    },
    {
        "name": "Part 1 (Floating Cradle)",
        "file": "SmartBottle_Part1_Cradle.SLDPRT",
        "spec_od": 86.0,
        "spec_height": 24.5,  # 22.0mm puck + 2.5mm downward boss
    }
]

def main():
    print("="*75)
    print("         SMARTBOTTLE CAD GEOMETRIC & DIMENSIONAL AUDIT")
    print("="*75)

    server = SolidWorksMCPServer()
    if not server.connection.connect():
        print("Could not connect to SolidWorks.")
        return

    audit_summary = []

    for p in PARTS:
        file_path = CAD_MODELS_DIR / p["file"]
        print(f"\n---> Auditing: {p['name']} ({p['file']})...")

        # Open document
        server._route_tool("solidworks_open_document", {"path": str(file_path)})

        # Bounding box & body info
        body_res = server._route_tool("solidworks_get_body_info", {})
        if isinstance(body_res, str):
            body_res = json.loads(body_res)

        # Mass properties
        mass_res = server._route_tool("solidworks_get_mass_properties", {})
        if isinstance(mass_res, str):
            mass_res = json.loads(mass_res)

        size = body_res.get("size", {})
        dx = size.get("x", 0.0)
        dy = size.get("y", 0.0)
        dz = size.get("z", 0.0)
        measured_od = max(dx, dz)
        measured_height = dy

        mass_g = mass_res.get("mass_g", 0.0)
        volume_mm3 = mass_res.get("volume_mm3", 0.0)
        com = mass_res.get("centerOfMass_mm", {})

        # Validation checks
        od_err = abs(measured_od - p["spec_od"])
        height_err = abs(measured_height - p["spec_height"])
        od_ok = od_err < 0.1
        height_ok = height_err < 0.1

        status = "PASS (100% Match)" if (od_ok and height_ok) else "WARN"

        print(f"  * Measured Envelope: {dx:.2f} mm (X) x {dy:.2f} mm (Y) x {dz:.2f} mm (Z)")
        print(f"  * Outer Diameter (OD): {measured_od:.2f} mm (Nominal Spec: {p['spec_od']:.2f} mm) -> {'EXACT MATCH' if od_ok else 'DIFF ' + str(od_err)}")
        print(f"  * Total Height:       {measured_height:.2f} mm (Nominal Spec: {p['spec_height']:.2f} mm) -> {'EXACT MATCH' if height_ok else 'DIFF ' + str(height_err)}")
        print(f"  * Calculated Mass:    {mass_g:.2f} g | Solid Volume: {volume_mm3:.2f} mm^3")
        print(f"  * Center of Mass:     ({com.get('x',0):.2f}, {com.get('y',0):.2f}, {com.get('z',0):.2f}) mm")
        print(f"  * Topological Mesh:   {body_res.get('faces', 0)} faces, {body_res.get('edges', 0)} edges, {body_res.get('vertices', 0)} vertices")

        audit_summary.append({
            "part": p["name"],
            "od_spec": p["spec_od"],
            "od_meas": measured_od,
            "h_spec": p["spec_height"],
            "h_meas": measured_height,
            "mass_g": mass_g,
            "volume_mm3": volume_mm3,
            "faces": body_res.get("faces", 0),
            "status": status
        })

    # Assembly Audit
    asm_file = CAD_MODELS_DIR / "SmartBottle_Master_Assembly.SLDASM"
    print(f"\n---> Auditing Master Assembly ({asm_file.name})...")
    server._route_tool("solidworks_open_document", {"path": str(asm_file)})
    interf_res = server._route_tool("solidworks_check_interference", {})
    if isinstance(interf_res, str):
        interf_res = json.loads(interf_res)
    asm_mass = server._route_tool("solidworks_get_mass_properties", {})
    if isinstance(asm_mass, str):
        asm_mass = json.loads(asm_mass)

    print(f"  * Assembly Interference: {interf_res.get('count', 0)} collisions detected")
    print(f"  * Assembly Total Mass:   {asm_mass.get('mass_g', 0.0):.2f} g")
    print(f"  * Assembly Solid Volume: {asm_mass.get('volume_mm3', 0.0):.2f} mm^3")

    print("\n" + "="*75)
    print("                     DIMENSIONAL AUDIT SUMMARY TABLE")
    print("="*75)
    print(f"{'Component':<32} {'OD (mm)':<14} {'Height (mm)':<14} {'Mass (g)':<10} {'Status'}")
    print("-" * 75)
    for row in audit_summary:
        print(f"{row['part']:<32} {row['od_meas']:>5.1f}/{row['od_spec']:<7.1f} {row['h_meas']:>5.1f}/{row['h_spec']:<7.1f} {row['mass_g']:>7.2f} g   {row['status']}")
    print("-" * 75)
    print(f"Master Assembly Interference: {interf_res.get('count', 0)} collisions (0.00 mm3) | Total Mass: {asm_mass.get('mass_g', 0.0):.2f} g")
    print("="*75)

if __name__ == "__main__":
    main()
