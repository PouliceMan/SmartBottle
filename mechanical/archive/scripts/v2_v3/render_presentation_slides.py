import sys
import os
from pathlib import Path
import win32com.client
import pythoncom

SW_MCP_APP = r"C:\Users\poulv\AppData\Local\SolidWorksMCP\app"
if SW_MCP_APP not in sys.path:
    sys.path.append(SW_MCP_APP)

from server import SolidWorksMCPServer

BASE_DIR = Path(r"c:\Users\poulv\OneDrive - Danmarks Tekniske Universitet\0DTU-Sunshine\Semestre\5. semester (Efteraar 2026 - SKKU)\EQI2008 Engineering Design\03 Projekter & Eget Arbejde\SmartBottle")
CAD_DIR = BASE_DIR / "mechanical" / "cad_models"
EXPORTS_DIR = CAD_DIR / "exports" / "presentation_slides"
EXPORTS_DIR.mkdir(parents=True, exist_ok=True)

server = SolidWorksMCPServer()
if not server.connection.connect():
    print("[!] Connection failed")
    sys.exit(1)

app = server.connection.app
app.Visible = True

asm_path = str(CAD_DIR / "SmartBottle_v2.0_Master_Assembly.SLDASM")
print(f"[*] Opening master assembly: {asm_path}")
doc = server.connection.open_document(asm_path, 2)
if not doc:
    print("[!] Could not open doc")
    sys.exit(1)

# Disable all planes, sketches, coordinate systems, annotations
print("[*] Hiding construction planes, sketches, coordinate systems...")
for toggle in [1, 2, 4, 8, 16, 32, 64, 128, 478]:
    try:
        app.SetUserPreferenceToggle(toggle, False if toggle != 478 else True)
    except Exception:
        pass

try:
    app.SetUserPreferenceToggle(5, True) # Perspective
    app.SetUserPreferenceToggle(228, True) # Shadows in shaded
    app.SetUserPreferenceToggle(277, True) # Ambient Occlusion
except Exception as e:
    print(f"[-] View pref warning: {e}")

# Color palette: [R, G, B, Ambient, Diffuse, Specular, Shininess, Transparency, Emission]
PALETTE = {
    "Part1_Cradle": [0.90, 0.92, 0.95, 0.4, 0.7, 0.3, 0.4, 0.0, 0.0],       # Satin Light Ceramic White
    "Part1B_ClampCollar": [0.28, 0.30, 0.34, 0.4, 0.6, 0.7, 0.8, 0.0, 0.0],  # Anodized Dark Titanium
    "Part4_MidChassis": [0.18, 0.20, 0.22, 0.3, 0.6, 0.3, 0.3, 0.0, 0.0],    # Matte Tech Charcoal
    "Part2_DiffuserRing": [0.0, 0.85, 0.95, 0.8, 0.9, 0.9, 0.9, 0.35, 0.6],  # Luminous Cyan Light Ring
    "Part5_Baseplate": [0.13, 0.14, 0.15, 0.3, 0.6, 0.2, 0.2, 0.0, 0.0],     # Dark Obsidian Base
    "LoadCell": [0.82, 0.84, 0.86, 0.5, 0.7, 0.8, 0.8, 0.0, 0.0],            # Polished Billet Aluminum
}

comps = doc.GetComponents(False)
print(f"[*] Applying presentation color palette to {len(comps)} components...")
for c in comps:
    name = c.Name2
    target_color = None
    if "Part1_Cradle" in name:
        target_color = PALETTE["Part1_Cradle"]
    elif "Part1B_ClampCollar" in name:
        target_color = PALETTE["Part1B_ClampCollar"]
    elif "Part4_MidChassis" in name:
        target_color = PALETTE["Part4_MidChassis"]
    elif "Part2_DiffuserRing" in name:
        target_color = PALETTE["Part2_DiffuserRing"]
    elif "Part5_Baseplate" in name:
        target_color = PALETTE["Part5_Baseplate"]
    elif "LoadCell" in name:
        target_color = PALETTE["LoadCell"]
    
    if target_color:
        try:
            c.MaterialPropertyValues = target_color
            print(f"   [+] Styled {name}")
        except Exception as e:
            print(f"   [-] Failed to style {name}: {e}")

# 1. Capture Clean Isometric Assembly View
print("[*] Capturing View 1: Clean Assembled View...")
server._route_tool("solidworks_capture_views", {
    "views": ["ISOMETRIC", "FRONT", "RIGHT"],
    "outputDir": str(EXPORTS_DIR),
    "prefix": "Slide_1_SmartBottle_Styled"
})

# 2. Section View (Cut away front half to reveal inside)
print("[*] Creating 90mm cross-section cut...")
server._route_tool("solidworks_create_sketch", {"plane": "Top"})
server._route_tool("solidworks_sketch_rectangle", {"width": 120.0, "height": 80.0, "centerX": 0.0, "centerY": -40.0})
server._route_tool("solidworks_exit_sketch", {})
server._route_tool("solidworks_create_cut_extrusion", {"depth": 90.0, "reverse": True})

print("[*] Capturing View 2: High-Resolution Section Views (Load Cell & Overload Stop)...")
server._route_tool("solidworks_capture_views", {
    "views": ["ISOMETRIC", "FRONT"],
    "outputDir": str(EXPORTS_DIR),
    "prefix": "Slide_2_Internal_Section_Cut"
})

title = doc.GetTitle() if callable(doc.GetTitle) else doc.GetTitle
app.QuitDoc(str(title))
print("[+] Closed assembly without saving temporary section cut.")

print("\n[+] SUCCESS! All presentation slide renders generated in:")
print(f"    {EXPORTS_DIR}")
