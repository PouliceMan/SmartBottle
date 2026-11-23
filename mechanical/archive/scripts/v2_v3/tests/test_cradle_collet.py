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

target = CAD_MODELS_DIR / "SmartBottle_Part1_Cradle.SLDPRT"
if target.exists():
    try: target.unlink()
    except Exception: pass

print("\n[*] Building Part 1: Floating Cradle with Integrated Collet Fingers...")
server._route_tool("solidworks_new_part", {})

# 1. Base Revolve:
# Creates the main body of Part 1 including:
# - Solid base puck (OD 86 mm, from Y = 0 to Y = 6.0 mm)
# - Watertight solid floor at Y = 6.0 mm
# - Well bore ID 74.2 mm (R = 37.1 mm) from Y = 6.0 mm to Y = 24.0 mm
# - Collet neck outer profile (Y = 6.0 mm to Y = 24.0 mm)

server._route_tool("solidworks_create_sketch", {"plane": "Front"})
server._route_tool("solidworks_sketch_centerline", {"x1": 0.0, "y1": -5.0, "x2": 0.0, "y2": 30.0})

# Cross-section profile on X > 0:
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
    server._route_tool("solidworks_sketch_line", {
        "x1": pt1[0], "y1": pt1[1],
        "x2": pt2[0], "y2": pt2[1]
    })

server._route_tool("solidworks_exit_sketch", {})
revolve_res = server._route_tool("solidworks_revolve", {"angle": 360.0})
print("   [+] Main Cradle Revolve result:", revolve_res)

# 2. Reference Plane at Y = 24.0 mm for cutting slits
ref_plane_res = server._route_tool("solidworks_ref_plane", {
    "type": "OFFSET",
    "referencePlane": "Top",
    "offset": 24.0
})
print("   [+] Reference plane at Y=24mm:", ref_plane_res)

# 3. 6x Axial Relief Slits to create the 6 Compliant Collet Fingers:
# Slits cut through the wall from Y = 24.0 mm down to Y = 7.5 mm (leaving 1.5mm intact above the 6.0mm floor for watertightness)
server._route_tool("solidworks_create_sketch", {"plane": "Plane1"})
w_half = 0.8
for i in range(6):
    angle_deg = i * 60.0
    rad = math.radians(angle_deg)
    cos_a = math.cos(rad)
    sin_a = math.sin(rad)
    
    r_in = 35.0
    r_out = 42.0
    
    # Corners of rectangular slit:
    p1 = (r_in * cos_a - w_half * sin_a, r_in * sin_a + w_half * cos_a)
    p2 = (r_out * cos_a - w_half * sin_a, r_out * sin_a + w_half * cos_a)
    p3 = (r_out * cos_a + w_half * sin_a, r_out * sin_a - w_half * cos_a)
    p4 = (r_in * cos_a + w_half * sin_a, r_in * sin_a - w_half * cos_a)
    
    server._route_tool("solidworks_sketch_line", {"x1": p1[0], "y1": p1[1], "x2": p2[0], "y2": p2[1]})
    server._route_tool("solidworks_sketch_line", {"x1": p2[0], "y1": p2[1], "x2": p3[0], "y2": p3[1]})
    server._route_tool("solidworks_sketch_line", {"x1": p3[0], "y1": p3[1], "x2": p4[0], "y2": p4[1]})
    server._route_tool("solidworks_sketch_line", {"x1": p4[0], "y1": p4[1], "x2": p1[0], "y2": p1[1]})

server._route_tool("solidworks_exit_sketch", {})
# Cut extrusion down 16.5 mm (from Y = 24.0 down to Y = 7.5 mm)
cut_slits = server._route_tool("solidworks_create_cut_extrusion", {"depth": 16.5})
print("   [+] 6x Collet Slits cut result:", cut_slits)

# 4. Downward Labyrinth Skirt (OD 86 mm, ID 83 mm, drops 4.0 mm below base to Y = -4.0 mm)
server._route_tool("solidworks_create_sketch", {"plane": "Top"})
server._route_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 43.0})
server._route_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 41.5})
server._route_tool("solidworks_exit_sketch", {})
server._route_tool("solidworks_create_extrusion", {"depth": 4.0, "reverse": True, "merge": True})

# 5. Underside Optical Recess (ID 72 mm to OD 83 mm, cuts 3.2 mm upward into base)
server._route_tool("solidworks_create_sketch", {"plane": "Top"})
server._route_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 41.5})
server._route_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 36.0})
server._route_tool("solidworks_exit_sketch", {})
server._route_tool("solidworks_create_cut_extrusion", {"depth": 3.2, "reverse": False})

# 6. Underside Load Cell Cantilever Interface Boss:
# Centered at Z = -11.0 mm (sketch Y = -11.0 mm), 14 x 22 mm, extrudes downward 2.5 mm
server._route_tool("solidworks_create_sketch", {"plane": "Top"})
server._route_tool("solidworks_sketch_rectangle", {"width": 14.0, "height": 22.0, "centerX": 0.0, "centerY": -11.0})
server._route_tool("solidworks_exit_sketch", {})
server._route_tool("solidworks_create_extrusion", {"depth": 2.5, "reverse": True, "merge": True})

# 7. Underside M3 blind holes (2x Ø3.0mm x 2.0mm deep @ 15mm pitch)
server._route_tool("solidworks_create_sketch", {"plane": "Top"})
server._route_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": -18.5, "radius": 1.5})
server._route_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": -3.5, "radius": 1.5})
server._route_tool("solidworks_exit_sketch", {})
server._route_tool("solidworks_create_cut_extrusion", {"depth": 2.0, "reverse": False})

# 8. 2x Torsion Limit Stop Lugs on underside of labyrinth skirt (at X = +/- 41.2 mm):
# Width 5.0 mm (along Y), protruding inward by 1.2 mm (from R = 41.5 to R = 40.3 mm)
server._route_tool("solidworks_create_sketch", {"plane": "Top"})
server._route_tool("solidworks_sketch_rectangle", {"width": 2.0, "height": 5.0, "centerX": 41.0, "centerY": 0.0})
server._route_tool("solidworks_sketch_rectangle", {"width": 2.0, "height": 5.0, "centerX": -41.0, "centerY": 0.0})
server._route_tool("solidworks_exit_sketch", {})
server._route_tool("solidworks_create_extrusion", {"depth": 3.0, "reverse": True, "merge": True})

# Save and capture inspection views
server._route_tool("solidworks_save_document", {"path": str(target)})
server._route_tool("solidworks_capture_views", {
    "views": ["ISOMETRIC", "FRONT", "TOP", "BOTTOM"],
    "outputDir": str(INSPECTION_DIR),
    "prefix": "SmartBottle_Part1_Cradle"
})
server._route_tool("solidworks_close_document", {})
print(f"   [+] Saved and rendered {target.name} successfully!")
