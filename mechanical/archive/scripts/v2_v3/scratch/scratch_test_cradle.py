"""
test_cradle_direction.py
Test script to verify exact extrusion direction on Plane3 in Cradle.
"""
import sys
from pathlib import Path

SW_MCP_APP = r"C:\Users\poulv\AppData\Local\SolidWorksMCP\app"
if SW_MCP_APP not in sys.path:
    sys.path.append(SW_MCP_APP)

from server import SolidWorksMCPServer

server = SolidWorksMCPServer()
if not server.connection.connect():
    print("Failed to connect")
    sys.exit(1)

app = server.connection.app
app.Visible = True

# Build a test part
server._route_tool("solidworks_new_part", {})
doc = server.connection.app.ActiveDoc

# 1. Base floor at Y=25 to 27
server._route_tool("solidworks_create_sketch", {"plane": "Front"})
server._route_tool("solidworks_sketch_centerline", {"x1": 0.0, "y1": 0.0, "x2": 0.0, "y2": 40.0})
profile = [
    (0.0, 25.0),
    (40.0, 25.0),
    (40.0, 27.0),
    (0.0, 27.0),
    (0.0, 25.0)
]
for i in range(len(profile) - 1):
    server._route_tool("solidworks_sketch_line", {
        "x1": profile[i][0], "y1": profile[i][1],
        "x2": profile[i+1][0], "y2": profile[i+1][1]
    })
server._route_tool("solidworks_exit_sketch", {})
server._route_tool("solidworks_revolve", {"angle": 360.0})

# 2. Offset plane from Top at offset 25.0
server._route_tool("solidworks_ref_plane", {"type": "OFFSET", "referencePlane": "Top", "offset": 25.0})
server._route_tool("solidworks_create_sketch", {"plane": "Plane1"})
server._route_tool("solidworks_sketch_rectangle", {"width": 14.0, "height": 22.0, "centerX": 0.0, "centerY": 11.0})
server._route_tool("solidworks_exit_sketch", {})

# Directly call FeatureExtrusion2 with Dir=True (argument 3)
feat = doc.FeatureManager.FeatureExtrusion2(
    True,   # Sd
    False,  # Flip
    True,   # Dir (REVERSE DIRECTION!)
    0,      # T1 = Blind
    0,      # T2
    0.011,  # D1 = 11mm
    0.0,    # D2
    False, False, False, False, 0.0, 0.0, False, False, False, False,
    True,   # Merge
    True, True, 0, 0, False
)
print("Created feature:", feat.Name if feat else "None")

# Get bounding box to check Y range
f = doc.FirstFeature
box = doc.GetPartBox(True)
print(f"Bounding Box with Dir=True: Y_min = {box[1]*1000:.2f} mm, Y_max = {box[4]*1000:.2f} mm")

title = doc.GetTitle() if callable(doc.GetTitle) else doc.GetTitle
app.QuitDoc(str(title))
