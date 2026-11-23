import sys
import os
import shutil
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')

SW_MCP_APP = r"C:\Users\poulv\AppData\Local\SolidWorksMCP\app"
if SW_MCP_APP not in sys.path:
    sys.path.append(SW_MCP_APP)

from server import SolidWorksMCPServer

BASE_DIR = Path(r"C:\Sunshine\Semestre\5. semester (Efteraar 2026 - SKKU)\EQI2008 Engineering Design\03 Projekter & Eget Arbejde\SmartBottle")
CAD_DIR = BASE_DIR / "mechanical" / "cad_models"
INSP_V2 = CAD_DIR / "exports" / "v2" / "inspection"
ARTIFACTS_DIR = Path(r"C:\Users\poulv\.gemini\antigravity\brain\b6fd1167-56ac-42c9-94f8-41184516a3ec")

server = SolidWorksMCPServer()
if not server.connection.connect():
    print("[!] Connection failed")
    sys.exit(1)

app = server.connection.app
app.Visible = True

asm_target = CAD_DIR / "SmartBottle_v2.0_Master_Assembly.SLDASM"
print(f"[*] Opening {asm_target.name}...")
server._route_tool("solidworks_open_document", {"path": str(asm_target)})
doc = app.ActiveDoc

# Cross Section cut
print("[*] Creating 90mm cross-section cut...")
server._route_tool("solidworks_create_sketch", {"plane": "Top"})
server._route_tool("solidworks_sketch_rectangle", {"width": 120.0, "height": 80.0, "centerX": 0.0, "centerY": -40.0})
server._route_tool("solidworks_exit_sketch", {})
server._route_tool("solidworks_create_cut_extrusion", {"depth": 90.0, "reverse": True})

print("[*] Capturing Front and Isometric Section Views...")
server._route_tool("solidworks_capture_views", {
    "views": ["FRONT", "ISOMETRIC"],
    "outputDir": str(INSP_V2),
    "prefix": "SmartBottle_v2.0_Section_CloseUp"
})

title = doc.GetTitle() if callable(doc.GetTitle) else doc.GetTitle
app.QuitDoc(str(title))
print("[+] Closed assembly without saving section cut into master CAD.")

# Copy all v2 inspection images to artifacts
print("[*] Copying renders to Artifacts directory...")
for f in INSP_V2.glob("*.png"):
    dest_name = f.name.replace("SmartBottle_v20_", "v2_").replace("SmartBottle_v2.0_", "v2_")
    shutil.copy(f, ARTIFACTS_DIR / dest_name)
    print(f"   [+] Copied {f.name} -> {dest_name}")

print("\n[+] SUCCESS! All v2 section views captured and copied to artifacts.")
