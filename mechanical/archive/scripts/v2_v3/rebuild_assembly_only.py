"""
rebuild_assembly_only.py
Rebuild SmartBottle v2.0 Master Assembly with the updated Clamp Collar and capture renders.
"""
import sys
import shutil
from pathlib import Path

SW_MCP_APP = r"C:\Users\poulv\AppData\Local\SolidWorksMCP\app"
if SW_MCP_APP not in sys.path:
    sys.path.append(SW_MCP_APP)

from server import SolidWorksMCPServer

server = SolidWorksMCPServer()
if not server.connection.connect():
    print("[!] Connection failed")
    sys.exit(1)

app = server.connection.app
app.Visible = True

BASE_DIR = Path(r"C:\Sunshine\Semestre\5. semester (Efteraar 2026 - SKKU)\EQI2008 Engineering Design\03 Projekter & Eget Arbejde\SmartBottle")
CAD_DIR = BASE_DIR / "mechanical" / "cad_models"
COTS_DIR = CAD_DIR / "cots"
EXPORTS_V2 = CAD_DIR / "exports" / "v2"
INSP_V2 = EXPORTS_V2 / "inspection"
ARTIFACTS_DIR = Path(r"C:\Users\poulv\.gemini\antigravity\brain\b6fd1167-56ac-42c9-94f8-41184516a3ec")

def setup_clean_viewport(doc):
    try:
        doc.ClearSelection2(True)
        f = doc.FirstFeature() if callable(getattr(doc, "FirstFeature", None)) else getattr(doc, "FirstFeature", None)
        while f:
            t = (f.GetTypeName2() if callable(getattr(f, "GetTypeName2", None)) else getattr(f, "GetTypeName2", "")).lower()
            if any(k in t for k in ["helix", "spiral", "curve"]):
                f.Select2(False, 0)
                doc.BlankRefGeom()
            f = f.GetNextFeature() if callable(getattr(f, "GetNextFeature", None)) else getattr(f, "GetNextFeature", None)
        doc.ClearSelection2(True)
    except Exception:
        pass
    try:
        doc.Extension.RemoveMaterialProperty(1, "")
        doc.Extension.RemoveMaterialProperty(0, "")
    except Exception:
        pass
    try:
        doc.SetUserPreferenceToggle(2, False)   # Planes
        doc.SetUserPreferenceToggle(3, False)   # Sketches
        doc.SetUserPreferenceToggle(4, False)   # Curves
        doc.SetUserPreferenceToggle(5, False)   # Axes
        doc.SetUserPreferenceToggle(10, False)  # Origins
        doc.SetUserPreferenceToggle(195, True)  # Hide all types
        doc.ViewDisplayShaded()
    except Exception:
        pass

asm_target = CAD_DIR / "SmartBottle_v2.0_Master_Assembly.SLDASM"
print("\n" + "="*70)
print("  REBUILDING SMARTBOTTLE v2.0 MASTER ASSEMBLY (UPDATED CLAMP COLLAR)")
print("="*70)

server._route_tool("solidworks_new_assembly", {})
doc = app.ActiveDoc

# 1. Part 5 Baseplate v2.0
p5 = CAD_DIR / "SmartBottle_v2.0_Part5_Baseplate.SLDPRT"
server._route_tool("solidworks_insert_component", {"path": str(p5), "x": 0.0, "y": 0.0, "z": 0.0})

# 2. Part 2 Diffuser Ring v2.0
p2 = CAD_DIR / "SmartBottle_v2.0_Part2_DiffuserRing.SLDPRT"
server._route_tool("solidworks_insert_component", {"path": str(p2), "x": 0.0, "y": 6.0, "z": 0.0})

# 3. Part 4 Mid-Chassis v2.0
p4 = CAD_DIR / "SmartBottle_v2.0_Part4_MidChassis.SLDPRT"
server._route_tool("solidworks_insert_component", {"path": str(p4), "x": 0.0, "y": 8.0, "z": 0.0})

# 4. COTS Load Cell 1kg
plc = COTS_DIR / "COTS_LoadCell_1kg.SLDPRT"
if plc.exists():
    server._route_tool("solidworks_insert_component", {"path": str(plc), "x": 0.0, "y": 22.0, "z": 0.0})

# 5. Part 1 Cradle v2.0
p1 = CAD_DIR / "SmartBottle_v2.0_Part1_Cradle.SLDPRT"
server._route_tool("solidworks_insert_component", {"path": str(p1), "x": 0.0, "y": 11.0, "z": 0.0})

# 6. Part 1B Clamp Collar v2.0 (New H=22mm collar)
p1b = CAD_DIR / "SmartBottle_v2.0_Part1B_ClampCollar.SLDPRT"
server._route_tool("solidworks_insert_component", {"path": str(p1b), "x": 0.0, "y": 36.0, "z": 0.0})

# Mates
print("   Applying kinematic mates...")
server._route_tool("solidworks_add_mate", {
    "mateType": "COINCIDENT",
    "entity1": {"plane": "Front", "component": "SmartBottle_v2.0_Part5_Baseplate-1"},
    "entity2": {"plane": "Front", "component": "SmartBottle_v2.0_Part4_MidChassis-1"}
})
server._route_tool("solidworks_add_mate", {
    "mateType": "COINCIDENT",
    "entity1": {"plane": "Right", "component": "SmartBottle_v2.0_Part5_Baseplate-1"},
    "entity2": {"plane": "Right", "component": "SmartBottle_v2.0_Part4_MidChassis-1"}
})
server._route_tool("solidworks_add_mate", {
    "mateType": "DISTANCE", "distance": 8.0,
    "entity1": {"plane": "Top", "component": "SmartBottle_v2.0_Part5_Baseplate-1"},
    "entity2": {"plane": "Top", "component": "SmartBottle_v2.0_Part4_MidChassis-1"}
})

server._route_tool("solidworks_add_mate", {
    "mateType": "COINCIDENT",
    "entity1": {"plane": "Front", "component": "SmartBottle_v2.0_Part5_Baseplate-1"},
    "entity2": {"plane": "Front", "component": "SmartBottle_v2.0_Part2_DiffuserRing-1"}
})
server._route_tool("solidworks_add_mate", {
    "mateType": "COINCIDENT",
    "entity1": {"plane": "Right", "component": "SmartBottle_v2.0_Part5_Baseplate-1"},
    "entity2": {"plane": "Right", "component": "SmartBottle_v2.0_Part2_DiffuserRing-1"}
})
server._route_tool("solidworks_add_mate", {
    "mateType": "DISTANCE", "distance": 6.0,
    "entity1": {"plane": "Top", "component": "SmartBottle_v2.0_Part5_Baseplate-1"},
    "entity2": {"plane": "Top", "component": "SmartBottle_v2.0_Part2_DiffuserRing-1"}
})

if plc.exists():
    server._route_tool("solidworks_add_mate", {
        "mateType": "COINCIDENT",
        "entity1": {"plane": "Front", "component": "SmartBottle_v2.0_Part5_Baseplate-1"},
        "entity2": {"plane": "Front", "component": "COTS_LoadCell_1kg-1"}
    })
    server._route_tool("solidworks_add_mate", {
        "mateType": "COINCIDENT",
        "entity1": {"plane": "Right", "component": "SmartBottle_v2.0_Part5_Baseplate-1"},
        "entity2": {"plane": "Right", "component": "COTS_LoadCell_1kg-1"}
    })
    server._route_tool("solidworks_add_mate", {
        "mateType": "DISTANCE", "distance": 22.0,
        "entity1": {"plane": "Top", "component": "SmartBottle_v2.0_Part5_Baseplate-1"},
        "entity2": {"plane": "Top", "component": "COTS_LoadCell_1kg-1"}
    })

server._route_tool("solidworks_add_mate", {
    "mateType": "COINCIDENT",
    "entity1": {"plane": "Front", "component": "SmartBottle_v2.0_Part5_Baseplate-1"},
    "entity2": {"plane": "Front", "component": "SmartBottle_v2.0_Part1_Cradle-1"}
})
server._route_tool("solidworks_add_mate", {
    "mateType": "COINCIDENT",
    "entity1": {"plane": "Right", "component": "SmartBottle_v2.0_Part5_Baseplate-1"},
    "entity2": {"plane": "Right", "component": "SmartBottle_v2.0_Part1_Cradle-1"}
})
server._route_tool("solidworks_add_mate", {
    "mateType": "DISTANCE", "distance": 11.0,
    "entity1": {"plane": "Top", "component": "SmartBottle_v2.0_Part5_Baseplate-1"},
    "entity2": {"plane": "Top", "component": "SmartBottle_v2.0_Part1_Cradle-1"}
})

server._route_tool("solidworks_add_mate", {
    "mateType": "COINCIDENT",
    "entity1": {"plane": "Front", "component": "SmartBottle_v2.0_Part1_Cradle-1"},
    "entity2": {"plane": "Front", "component": "SmartBottle_v2.0_Part1B_ClampCollar-1"}
})
server._route_tool("solidworks_add_mate", {
    "mateType": "COINCIDENT",
    "entity1": {"plane": "Right", "component": "SmartBottle_v2.0_Part1_Cradle-1"},
    "entity2": {"plane": "Right", "component": "SmartBottle_v2.0_Part1B_ClampCollar-1"}
})
server._route_tool("solidworks_add_mate", {
    "mateType": "DISTANCE", "distance": 25.0,
    "entity1": {"plane": "Top", "component": "SmartBottle_v2.0_Part1_Cradle-1"},
    "entity2": {"plane": "Top", "component": "SmartBottle_v2.0_Part1B_ClampCollar-1"}
})
print("   [+] Assembly mated.")

if asm_target.exists():
    try: asm_target.unlink()
    except Exception: pass

setup_clean_viewport(doc)
server._route_tool("solidworks_save_document", {"path": str(asm_target)})
server._route_tool("solidworks_save_document", {"path": str(EXPORTS_V2 / "SmartBottle_v2.0_Master_Assembly.STEP")})

# Orthographic views
server._route_tool("solidworks_capture_views", {
    "views": ["ISOMETRIC", "FRONT", "TOP"],
    "outputDir": str(INSP_V2), "prefix": "SmartBottle_v2.0_Master_Assembly"
})

# Cross section cut
print("   Capturing Cross Section...")
server._route_tool("solidworks_create_sketch", {"plane": "Top"})
server._route_tool("solidworks_sketch_rectangle", {"width": 120.0, "height": 80.0, "centerX": 0.0, "centerY": -40.0})
server._route_tool("solidworks_exit_sketch", {})
server._route_tool("solidworks_create_cut_extrusion", {"depth": 90.0, "reverse": True})

setup_clean_viewport(doc)
server._route_tool("solidworks_capture_views", {
    "views": ["FRONT", "ISOMETRIC"],
    "outputDir": str(INSP_V2), "prefix": "SmartBottle_v2.0_Section_CloseUp"
})

app.QuitDoc(str(doc.GetTitle))
print("   [+] Saved and closed assembly!")

# Copy images
for f in INSP_V2.glob("*.png"):
    dest = ARTIFACTS_DIR / f.name.replace("SmartBottle_v20_", "v2_").replace("SmartBottle_v2.0_", "v2_")
    shutil.copy(f, dest)
    print(f"   [+] Copied: {dest.name}")

print("\n[+] ASSEMBLY REBUILD COMPLETE!")
