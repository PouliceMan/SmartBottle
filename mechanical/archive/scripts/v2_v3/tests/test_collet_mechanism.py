import sys
import os
import json
import math
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')

SW_MCP_APP = r"C:\Users\poulv\AppData\Local\SolidWorksMCP\app"
if SW_MCP_APP not in sys.path:
    sys.path.append(SW_MCP_APP)

from server import SolidWorksMCPServer

server = SolidWorksMCPServer()
if not server.connection.connect():
    print("[!] Failed to connect to SolidWorks.")
    sys.exit(1)

CAD_MODELS_DIR = Path(r"C:\Sunshine\Semestre\5. semester (Efteraar 2026 - SKKU)\EQI2008 Engineering Design\03 Projekter & Eget Arbejde\SmartBottle\mechanical\cad_models")
INSPECTION_DIR = CAD_MODELS_DIR / "exports" / "inspection"

target = CAD_MODELS_DIR / "SmartBottle_Part1B_ClampCollar.SLDPRT"
if target.exists():
    try: target.unlink()
    except Exception: pass

print("\n[*] Building Part 1B: Threaded Compression Clamp Collar...")
server._route_tool("solidworks_new_part", {})

# 1. Base Revolve:
# Outer cylinder OD 86.0 mm (R = 43.0 mm), Height 18.0 mm
# Internal profile:
# - Lower section (Y = 0 to Y = 9.0 mm): Cylindrical thread bore R = 39.5 mm
#   with 2x coarse buttress thread grooves (pitch 4.0 mm, depth 1.2 mm, 45° flank)
# - Upper section (Y = 9.0 to Y = 18.0 mm): 6° Conical compression ramp
#   R_inner goes from 38.5 mm at Y = 9.0 mm to 37.5 mm at Y = 16.0 mm, with lead-in chamfer to 39.0 mm at Y = 18.0 mm
# - Top flange: R_outer = 43.0 mm

server._route_tool("solidworks_create_sketch", {"plane": "Front"})
# Centerline along Y axis (revolve axis)
server._route_tool("solidworks_sketch_centerline", {"x1": 0.0, "y1": 0.0, "x2": 0.0, "y2": 25.0})

# Draw outer & inner half-cross-section profile in X-Y plane (X > 0)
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
    server._route_tool("solidworks_sketch_line", {
        "x1": pt1[0], "y1": pt1[1],
        "x2": pt2[0], "y2": pt2[1]
    })

server._route_tool("solidworks_exit_sketch", {})
revolve_res = server._route_tool("solidworks_revolve", {"angle": 360.0})
print("   [+] Collar Revolve result:", revolve_res)

# 2. Add 12x Ergonomic Grip Flutes along outer perimeter
# Cut 12 vertical semicircular flutes (R = 1.0 mm) into the OD 86.0 mm face
server._route_tool("solidworks_look_at_model", {"view": "TOP", "zoomToFit": True})
server._route_tool("solidworks_create_sketch", {"plane": "Top"})
for i in range(12):
    angle_deg = i * 30.0
    angle_rad = math.radians(angle_deg)
    cx = 43.0 * math.cos(angle_rad)
    cy = 43.0 * math.sin(angle_rad)
    server._route_tool("solidworks_sketch_circle", {"centerX": cx, "centerY": cy, "radius": 1.0})
server._route_tool("solidworks_exit_sketch", {})
cut_res = server._route_tool("solidworks_create_cut_extrusion", {"depth": 18.0, "endCondition": "THROUGH_ALL"})
print("   [+] Grip Flutes cut result:", cut_res)

# Save part and capture views
server._route_tool("solidworks_save_document", {"path": str(target)})
server._route_tool("solidworks_capture_views", {
    "views": ["ISOMETRIC", "FRONT", "TOP", "BOTTOM"],
    "outputDir": str(INSPECTION_DIR),
    "prefix": "SmartBottle_Part1B_ClampCollar"
})
server._route_tool("solidworks_close_document", {})
print(f"   [+] Saved and rendered {target.name} successfully!")
