"""
test_clean_visuals.py
Test script to verify doc.MaterialPropertyValues and viewport settings.
"""
import sys
SW_MCP_APP = r"C:\Users\poulv\AppData\Local\SolidWorksMCP\app"
if SW_MCP_APP not in sys.path:
    sys.path.append(SW_MCP_APP)

from server import SolidWorksMCPServer

server = SolidWorksMCPServer()
server.connection.connect()
app = server.connection.app
app.Visible = True

server._route_tool("solidworks_new_part", {})
doc = server.connection.app.ActiveDoc

# Set color to vibrant blue
# [R, G, B, Ambient, Diffuse, Specular, Shininess, Transparency, Emission]
doc.MaterialPropertyValues = [0.2, 0.5, 0.9, 0.5, 0.7, 0.3, 0.5, 0.0, 0.0]

# Hide planes and sketches
doc.SetUserPreferenceToggle(2, False)
doc.SetUserPreferenceToggle(3, False)
doc.SetUserPreferenceToggle(195, True)

print("Visual settings applied successfully!")
title = doc.GetTitle() if callable(doc.GetTitle) else doc.GetTitle
app.QuitDoc(str(title))
