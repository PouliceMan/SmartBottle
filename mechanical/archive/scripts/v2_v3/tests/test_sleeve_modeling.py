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

target = CAD_MODELS_DIR / "SmartBottle_Part3_BottleSleeve.SLDPRT"
if target.exists():
    try: target.unlink()
    except Exception: pass

print("\n[*] Building Part 3: Bottle Adapter Sleeve (Sko)...")
server._route_tool("solidworks_new_part", {})

# 1. Base Cylinder: OD 75.0mm x 26.0mm height
server._route_tool("solidworks_create_sketch", {"plane": "Top"})
server._route_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 37.5})
server._route_tool("solidworks_exit_sketch", {})
server._route_tool("solidworks_create_extrusion", {"depth": 26.0, "reverse": False})

# 2. Internal Tumbler Well: Ø72.2mm x 24.0mm deep (leaves 2.0mm floor)
server._route_tool("solidworks_look_at_model", {"view": "TOP", "zoomToFit": True})
server._route_tool("solidworks_create_sketch", {"faceX": 0.0, "faceY": 26.0, "faceZ": 0.0})
server._route_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 36.1})
server._route_tool("solidworks_exit_sketch", {})
server._route_tool("solidworks_create_cut_extrusion", {"depth": 24.0})

# 3. Outer Lower 5° Conical Taper (from Y=0 up to Y=13.0mm, reducing bottom OD to Ø71.5mm)
# Cut an annular taper around the lower 13mm
server._route_tool("solidworks_look_at_model", {"view": "FRONT", "zoomToFit": True})
server._route_tool("solidworks_create_sketch", {"plane": "Front"})
# Draw a centerline on Front plane along Y axis
server._route_tool("solidworks_sketch_centerline", {"startX": 0.0, "startY": 0.0, "endX": 0.0, "endY": 30.0})
# Draw cut profile on the right side (X > 0)
# Taper from R=35.75 at Y=0 to R=36.90 at Y=13.0, step to R=37.5 at Y=14.0, up to outer air
server._route_tool("solidworks_sketch_line", {"startX": 35.75, "startY": 0.0, "endX": 45.0, "endY": 0.0})
server._route_tool("solidworks_sketch_line", {"startX": 45.0, "startY": 0.0, "endX": 45.0, "endY": 14.0})
server._route_tool("solidworks_sketch_line", {"startX": 45.0, "startY": 14.0, "endX": 37.5, "endY": 14.0})
server._route_tool("solidworks_sketch_line", {"startX": 37.5, "startY": 14.0, "endX": 36.9, "endY": 13.0})
server._route_tool("solidworks_sketch_line", {"startX": 36.9, "startY": 13.0, "endX": 35.75, "endY": 0.0})
server._route_tool("solidworks_exit_sketch", {})
revolve_res = server._route_tool("solidworks_cut_revolve", {"angle": 360.0})
print("   [+] Taper cut revolve result:", revolve_res)

# 4. 3x Radial Bayonet Lugs (spaced 120° apart at Y=4.5 to Y=7.5mm)
# Lug dimensions: width 6.0mm, radial tip radius 38.3mm (protrusion 2.0mm beyond cone)
# Let's sketch the 3 lugs on a plane at Y=4.5mm or Top plane and extrude 3.0mm
server._route_tool("solidworks_create_sketch", {"plane": "Top"})
# 3 lugs around origin:
angles = [0.0, 120.0, 240.0]
for a in angles:
    rad = math.radians(a)
    cos_a = math.cos(rad)
    sin_a = math.sin(rad)
    # Lug center at R=37.0
    cx = 37.0 * cos_a
    cy = 37.0 * sin_a
    # Rectangle oriented or circle/slot
    # In sketch: draw 4 lines for each lug
    # Vector along lug axis: (cos_a, sin_a)
    # Normal vector: (-sin_a, cos_a)
    w_half = 3.0 # half width
    r_in = 35.0  # inside body
    r_out = 38.3 # outer tip
    
    p1 = (r_in * cos_a - w_half * sin_a, r_in * sin_a + w_half * cos_a)
    p2 = (r_out * cos_a - w_half * sin_a, r_out * sin_a + w_half * cos_a)
    p3 = (r_out * cos_a + w_half * sin_a, r_out * sin_a - w_half * cos_a)
    p4 = (r_in * cos_a + w_half * sin_a, r_in * sin_a - w_half * cos_a)
    
    server._route_tool("solidworks_sketch_line", {"startX": p1[0], "startY": p1[1], "endX": p2[0], "endY": p2[1]})
    server._route_tool("solidworks_sketch_line", {"startX": p2[0], "startY": p2[1], "endX": p3[0], "endY": p3[1]})
    server._route_tool("solidworks_sketch_line", {"startX": p3[0], "startY": p3[1], "endX": p4[0], "endY": p4[1]})
    server._route_tool("solidworks_sketch_line", {"startX": p4[0], "startY": p4[1], "endX": p1[0], "endY": p1[1]})

server._route_tool("solidworks_exit_sketch", {})
# Extrude lugs: from Y=4.5 to Y=7.5mm (depth 3.0mm)
# Top plane is Y=0, so if we extrude blind 7.5mm, it merges into lower section
lugs_res = server._route_tool("solidworks_create_extrusion", {"depth": 7.5, "reverse": False, "merge": True})
print("   [+] Lugs extrusion result:", lugs_res)

# Then cut away the bottom 4.5mm of the lugs so they sit from Y=4.5 to Y=7.5mm!
server._route_tool("solidworks_look_at_model", {"view": "FRONT", "zoomToFit": True})
server._route_tool("solidworks_create_sketch", {"plane": "Front"})
server._route_tool("solidworks_sketch_centerline", {"startX": 0.0, "startY": 0.0, "endX": 0.0, "endY": 10.0})
server._route_tool("solidworks_sketch_line", {"startX": 35.75, "startY": 0.0, "endX": 45.0, "endY": 0.0})
server._route_tool("solidworks_sketch_line", {"startX": 45.0, "startY": 0.0, "endX": 45.0, "endY": 4.5})
server._route_tool("solidworks_sketch_line", {"startX": 45.0, "startY": 4.5, "endX": 36.15, "endY": 4.5})
server._route_tool("solidworks_sketch_line", {"startX": 36.15, "startY": 4.5, "endX": 35.75, "endY": 0.0})
server._route_tool("solidworks_exit_sketch", {})
clean_res = server._route_tool("solidworks_cut_revolve", {"angle": 360.0})
print("   [+] Lugs undercut clean result:", clean_res)

# Save part
server._route_tool("solidworks_save_document", {"path": str(target)})
server._route_tool("solidworks_capture_views", {
    "views": ["ISOMETRIC", "FRONT", "TOP", "BOTTOM"],
    "outputDir": str(INSPECTION_DIR),
    "prefix": "SmartBottle_Part3_BottleSleeve"
})
server._route_tool("solidworks_close_document", {})
print(f"   [+] Saved and rendered {target.name} successfully!")
