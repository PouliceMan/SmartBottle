import sys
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

app = server.connection.app
server._route_tool("solidworks_new_part", {})
doc = app.ActiveDoc

print("[*] Testing cylinder + helix thread creation...")

# 1. Base Cylinder: OD 80mm x 20mm
server._route_tool("solidworks_create_sketch", {"plane": "Top"})
server._route_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 40.0})
server._route_tool("solidworks_exit_sketch", {})
server._route_tool("solidworks_create_extrusion", {"depth": 20.0, "reverse": False})

# 2. Sketch a circle on the top face or Top plane for helix definition
# Circle of diameter 80mm (R = 40.0mm)
server._route_tool("solidworks_create_sketch", {"plane": "Top"})
server._route_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 40.0})
server._route_tool("solidworks_exit_sketch", {})

# Select the circle sketch
doc.ClearSelection2(True)
sketch_feat = doc.FeatureByName("Sketch2")
sketch_feat.Select2(False, 0)

# Call InsertHelix
# ReverseDir: False (upwards in +Y)
# Taper: False
# TaperAngle: 0.0
# HelixType: 2 (Height and Pitch: 0=Pitch/Rev, 1=Height/Rev, 2=Height/Pitch, 3=Spiral)
# Height: 15.0mm = 0.015m
# Pitch: 4.0mm = 0.004m
# Revolution: 0.0 (computed from Height/Pitch)
# StartAngle: 0.0 rad
# Clockwise: True
try:
    helix_feat = doc.FeatureManager.InsertHelix(
        False,       # ReverseDir
        False,       # Taper
        0.0,         # TaperAngle
        2,           # HelixType (Height and Pitch)
        0.015,       # Height (15mm)
        0.004,       # Pitch (4mm)
        0.0,         # Revolution
        0.0,         # StartAngle (0 rad = on Right plane where X=40, Z=0)
        True         # Clockwise
    )
    print("   [+] InsertHelix result:", helix_feat)
    if helix_feat:
        print("   [+] Helix Name:", helix_feat.Name)
except Exception as e:
    print("   [!] InsertHelix failed:", e)

# Close doc
doc_title = doc.GetTitle() if callable(doc.GetTitle) else doc.GetTitle
app.QuitDoc(str(doc_title))
app.ExitApp()
