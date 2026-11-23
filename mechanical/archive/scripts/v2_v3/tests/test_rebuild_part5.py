import sys
import os
import json
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')

SW_MCP_APP = r"C:\Users\poulv\AppData\Local\SolidWorksMCP\app"
if SW_MCP_APP not in sys.path:
    sys.path.append(SW_MCP_APP)

from server import SolidWorksMCPServer

CAD_MODELS_DIR = Path(r"C:\Sunshine\Semestre\5. semester (Efteraar 2026 - SKKU)\EQI2008 Engineering Design\03 Projekter & Eget Arbejde\SmartBottle\mechanical\cad_models")
target = CAD_MODELS_DIR / "SmartBottle_Part5_Baseplate.SLDPRT"

# Delete file first so SaveAs is 100% clean
if target.exists():
    try:
        target.unlink()
        print(f"[+] Deleted old {target.name}")
    except Exception as e:
        print("Could not unlink target:", e)

server = SolidWorksMCPServer()
server.connection.connect()

print("[*] Rebuilding Part 5...")
server._route_tool("solidworks_new_part", {})

# 1. Base Cylinder OD 86 x 10mm (Y = 0.0 to 10.0)
server._route_tool("solidworks_create_sketch", {"plane": "Top"})
server._route_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 43.0})
server._route_tool("solidworks_exit_sketch", {})
server._route_tool("solidworks_create_extrusion", {"depth": 10.0, "reverse": False})

# 2. LiPo pocket (52 x 35 x 6.2mm deep, centered at model Z = -8.0mm -> sketch Y = +8.0)
server._route_tool("solidworks_look_at_model", {"view": "TOP", "zoomToFit": True})
server._route_tool("solidworks_create_sketch", {"faceX": 10.0, "faceY": 10.0, "faceZ": 10.0})
server._route_tool("solidworks_sketch_rectangle", {"width": 52.0, "height": 35.0, "centerX": 0.0, "centerY": 8.0})
server._route_tool("solidworks_exit_sketch", {})
res_lipo = server._route_tool("solidworks_create_cut_extrusion", {"depth": 6.2})
print("LiPo cut:", res_lipo)

# 3. TP4056 pocket (18.5 x 28.5 x 4.0mm deep, centered at model Z = +25.0mm -> sketch Y = -25.0)
server._route_tool("solidworks_look_at_model", {"view": "TOP", "zoomToFit": True})
server._route_tool("solidworks_create_sketch", {"faceX": 10.0, "faceY": 10.0, "faceZ": 10.0})
server._route_tool("solidworks_sketch_rectangle", {"width": 18.5, "height": 28.5, "centerX": 0.0, "centerY": -25.0})
server._route_tool("solidworks_exit_sketch", {})
res_tp = server._route_tool("solidworks_create_cut_extrusion", {"depth": 4.0})
print("TP4056 cut:", res_tp)

# 4. USB-C Port Cutout through outer perimeter (10.5 x 4.0mm deep, centered at sketch Y = -41.0)
server._route_tool("solidworks_look_at_model", {"view": "TOP", "zoomToFit": True})
server._route_tool("solidworks_create_sketch", {"faceX": 10.0, "faceY": 10.0, "faceZ": 10.0})
server._route_tool("solidworks_sketch_rectangle", {"width": 10.5, "height": 6.0, "centerX": 0.0, "centerY": -41.0})
server._route_tool("solidworks_exit_sketch", {})
res_usb = server._route_tool("solidworks_create_cut_extrusion", {"depth": 4.0})
print("USB cutout:", res_usb)

# 5. Qi Pocket in bottom face (Y=0.0): Ø49.0 x 1.5mm deep at R=35mm sample point
server._route_tool("solidworks_look_at_model", {"view": "BOTTOM", "zoomToFit": True})
server._route_tool("solidworks_create_sketch", {"faceX": 35.0, "faceY": 0.0, "faceZ": 0.0})
server._route_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 24.5})
server._route_tool("solidworks_exit_sketch", {})
res_qi = server._route_tool("solidworks_create_cut_extrusion", {"depth": 1.5})
print("Qi cut:", res_qi)

# 6. Friction ring groove: OD 82.5, ID 77.5 x 1.2mm deep on outer bottom face at R=35mm
server._route_tool("solidworks_look_at_model", {"view": "BOTTOM", "zoomToFit": True})
server._route_tool("solidworks_create_sketch", {"faceX": 35.0, "faceY": 0.0, "faceZ": 0.0})
server._route_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 41.25})
server._route_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 38.75})
server._route_tool("solidworks_exit_sketch", {})
res_fric = server._route_tool("solidworks_create_cut_extrusion", {"depth": 1.2})
print("Friction cut:", res_fric)

# 7. 3x M3 clearance holes on PCD Ø79.0mm (Through All)
server._route_tool("solidworks_create_sketch", {"plane": "Top"})
server._route_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": -39.5, "radius": 1.7})
server._route_tool("solidworks_sketch_circle", {"centerX": 34.208, "centerY": 19.75, "radius": 1.7})
server._route_tool("solidworks_sketch_circle", {"centerX": -34.208, "centerY": 19.75, "radius": 1.7})
server._route_tool("solidworks_exit_sketch", {})
res_holes = server._route_tool("solidworks_create_cut_extrusion", {"depth": 10.0, "endCondition": "THROUGH_ALL"})
print("Holes cut:", res_holes)

# Save Part 5
save_res = server._route_tool("solidworks_save_document", {"path": str(target)})
print("Save result:", save_res)

# Mass properties
mass = server._route_tool("solidworks_get_mass_properties", {})
print("Mass properties:", mass)

server._route_tool("solidworks_close_document", {})
print("[+] Part 5 completed successfully!")
