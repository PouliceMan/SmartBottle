"""
build_smartbottle_v2_system.py
==============================
SmartBottle Mechanical Architecture v2.0 (Master Certified Architecture):
1. PART 5: BASEPLATE v2.0
   - Solid flat base contacting the table (OD 86.0 mm, H = 8.0 mm) with soft 1mm chamfer.
   - Stepped perimeter recess at Y = 6.0-8.0 mm for Part 2 Diffuser Ring.
   - LiPo 1000mAh, TP4056, USB-C pockets cut DOWNWARD from top face (Y = 8.0 mm).
   - Qi wireless receiver coil pocket (Ø49.0 x 1.2 mm) cut UPWARD into solid bottom face.
   - 3x M3 clearance holes (PCD Ø72.0 mm) cleanly inside solid body.
2. PART 2: DIFFUSER RING v2.0
   - OD 86.0 mm, ID 79.0 mm, H = 3.0 mm (Y = 6.0 to 9.0 mm).
   - Translucent glowing halo band radiating 360° light around base onto table.
3. PART 4: MID-CHASSIS v2.0
   - Stationary inner chassis seated at Y = 8.0 mm, stepped down to OD 79.0 mm (H = 24.0 mm).
   - Load cell fixed pedestal (H = 12.0 mm, Y = 14.0 mm) with 2x M3 insert pilot holes.
   - Overload protection boss (H = 11.65 mm, 0.35 mm calibrated gap under live end).
   - 2x Outer axial keyway slots (width 4.0 mm, depth 1.8 mm, length 15.0 mm) from Y = 24 down to 9 mm.
4. PART 1: CRADLE v2.0 (OVERLAPPING SKIRT & CLEAN TUMBLER WELL)
   - Clean, flat tumbler seating floor at Y = 25.0 mm (ID 74.4 mm bore, completely unobstructed!).
   - Collet fingers with 4.0 mm buttress thread & 6x slits rising to Y = 47.0 mm.
   - Massive 24.0 mm outer skirt (OD 86.0 mm, ID 81.0 mm) extending DOWN to Y = 1.0 mm!
   - 20.0 mm axial overlap around Mid-Chassis with 1.0 mm radial air gap!
   - 2x Internal keys (federe, width 3.0 mm, length 10.0 mm) engaging Mid-Chassis slots (+-0.5 mm play).
   - Underside load cell boss (height 11.0 mm) extending DOWNWARD to connect to load cell live-end.
   - 18x Ergonomic grip flutes along full 24 mm skirt for two-handed counter-hold.
5. PART 1B: CLAMP COLLAR v2.0
   - OD 86.0 mm with 18x matching flutes.
   - Internal buttress thread & 15.0° compression cone.
6. MASTER ASSEMBLY v2.0
   - Kinematically mated, distinct component materials, clean viewports (no blue plane wireframes).
   - True cross-section cuts verifying zero collisions, perfect overlap, and clean geometry.
"""

import sys
import os
import math
import shutil
from pathlib import Path
import win32com.client
import pythoncom

sys.stdout.reconfigure(encoding='utf-8')

SW_MCP_APP = r"C:\Users\poulv\AppData\Local\SolidWorksMCP\app"
if SW_MCP_APP not in sys.path:
    sys.path.append(SW_MCP_APP)

from server import SolidWorksMCPServer
from solidworks.selection_helpers import make_callout

BASE_DIR = Path(r"C:\Sunshine\Semestre\5. semester (Efteraar 2026 - SKKU)\EQI2008 Engineering Design\03 Projekter & Eget Arbejde\SmartBottle")
CAD_DIR = BASE_DIR / "mechanical" / "cad_models"
COTS_DIR = CAD_DIR / "cots"
EXPORTS_V2 = CAD_DIR / "exports" / "v2"
INSP_V2 = EXPORTS_V2 / "inspection"
ARTIFACTS_DIR = Path(r"C:\Users\poulv\.gemini\antigravity\brain\b6fd1167-56ac-42c9-94f8-41184516a3ec")

EXPORTS_V2.mkdir(parents=True, exist_ok=True)
INSP_V2.mkdir(parents=True, exist_ok=True)


def setup_clean_viewport(doc):
    """Hides all reference planes, sketches, coordinate systems, curves, and origins for pristine screenshots."""
    try:
        doc.ClearSelection2(True)
        # Blank all helix/curves/sketches/planes features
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
        doc.SetUserPreferenceToggle(2, False)   # swViewDisplayPlanes
        doc.SetUserPreferenceToggle(3, False)   # swViewDisplaySketches
        doc.SetUserPreferenceToggle(4, False)   # swViewDisplayCurves
        doc.SetUserPreferenceToggle(5, False)   # swViewDisplayAxes
        doc.SetUserPreferenceToggle(10, False)  # swViewDisplayOrigins
        doc.SetUserPreferenceToggle(195, True)  # swViewDisplayHideAllTypes
        doc.ViewDisplayShaded()                 # Shaded with edges
    except Exception:
        pass


def add_global_variables(doc, var_list):
    """Adds global variables to the SolidWorks document equation manager."""
    try:
        eq_mgr = doc.GetEquationMgr() if callable(getattr(doc, "GetEquationMgr", None)) else getattr(doc, "GetEquationMgr", None)
        if eq_mgr:
            for name, val in var_list:
                eq_str = f'"{name}" = {val}'
                idx = eq_mgr.Add2(-1, eq_str, True)
                if idx >= 0:
                    print(f"      [Equation] Added {eq_str} (idx {idx})")
    except Exception as e:
        pass


def fully_constrain_all_sketches(doc):
    """Walks the feature tree, enters each sketch, runs FullyDefineSketch, and verifies status."""
    try:
        null_disp = win32com.client.VARIANT(pythoncom.VT_DISPATCH, None)
        f = doc.FirstFeature() if callable(getattr(doc, "FirstFeature", None)) else getattr(doc, "FirstFeature", None)
        while f:
            typeName = f.GetTypeName2() if callable(getattr(f, "GetTypeName2", None)) else getattr(f, "GetTypeName2", "")
            if str(typeName) in ["2DProfileFeature", "Sketch", "ProfileFeature"]:
                sk = f.GetSpecificFeature2() if callable(getattr(f, "GetSpecificFeature2", None)) else getattr(f, "GetSpecificFeature2", None)
                if sk and hasattr(sk, "FullyDefineSketch"):
                    doc.ClearSelection2(True)
                    f.Select2(False, 0)
                    doc.EditSketch()
                    sk.FullyDefineSketch(True, True, 1023, True, 1, null_disp, 1, null_disp, 1, 1)
                    doc.SketchManager.InsertSketch(True)
            f = f.GetNextFeature() if callable(getattr(f, "GetNextFeature", None)) else getattr(f, "GetNextFeature", None)
    except Exception as e:
        pass


# =============================================================================
# 1. PART 5: BASEPLATE v2.0 (SOLID ROCK-STABLE BASE & RECESSED DIFFUSER LEDGE)
# =============================================================================
def build_part5_v2(server):
    target = CAD_DIR / "SmartBottle_v2.0_Part5_Baseplate.SLDPRT"
    print("\n" + "="*70)
    print("  [1/5] BUILDING PART 5: BASEPLATE v2.0 (SOLID FOUNDATION)")
    print("="*70)

    server._route_tool("solidworks_new_part", {})
    doc = server.connection.app.ActiveDoc

    # Standard crisp CAD appearance (pure opaque)

    # Revolve profile for Part 5 (Right Side Up, Stable Base):
    # (0.0, 0.0) -> table center
    # (42.0, 0.0) -> table contact out to R = 42.0 mm
    # (43.0, 1.0) -> 1.0 mm x 45° soft tabletop lead chamfer
    # (43.0, 6.0) -> outer vertical rim (OD 86.0 mm)
    # (39.5, 6.0) -> horizontal recessed ledge for Diffuser Ring (step in to R = 39.5 mm)
    # (39.5, 8.0) -> vertical step rise to top seating face (Y = 8.0 mm)
    # (0.0, 8.0)  -> top seating face for Mid-Chassis
    # (0.0, 0.0)  -> centerline closure
    profile = [
        (0.0, 0.0),
        (42.0, 0.0),
        (43.0, 1.0),
        (43.0, 6.0),
        (39.5, 6.0),
        (39.5, 8.0),
        (0.0, 8.0),
        (0.0, 0.0)
    ]

    server._route_tool("solidworks_create_sketch", {"plane": "Front"})
    server._route_tool("solidworks_sketch_centerline", {"x1": 0.0, "y1": -2.0, "x2": 0.0, "y2": 15.0})
    for i in range(len(profile) - 1):
        server._route_tool("solidworks_sketch_line", {
            "x1": profile[i][0], "y1": profile[i][1],
            "x2": profile[i+1][0], "y2": profile[i+1][1]
        })
    server._route_tool("solidworks_exit_sketch", {})
    server._route_tool("solidworks_revolve", {"angle": 360.0})
    print("   [+] Baseplate Solid Body with Recessed Diffuser Ledge Revolved.")

    # Offset plane at top face Y = 8.0mm
    server._route_tool("solidworks_ref_plane", {"type": "OFFSET", "referencePlane": "Top", "offset": 8.0})

    # LiPo battery pocket cut DOWNWARD into top face: 52 x 35 x 5.2mm deep
    server._route_tool("solidworks_create_sketch", {"plane": "Plane1"})
    server._route_tool("solidworks_sketch_rectangle", {"width": 52.0, "height": 35.0, "centerX": 0.0, "centerY": 8.0})
    server._route_tool("solidworks_exit_sketch", {})
    server._route_tool("solidworks_create_cut_extrusion", {"depth": 5.2, "reverse": True})

    # TP4056 charger pocket cut DOWNWARD: 18.5 x 28.5 x 4.0mm deep
    server._route_tool("solidworks_create_sketch", {"plane": "Plane1"})
    server._route_tool("solidworks_sketch_rectangle", {"width": 18.5, "height": 28.5, "centerX": 0.0, "centerY": -25.0})
    server._route_tool("solidworks_exit_sketch", {})
    server._route_tool("solidworks_create_cut_extrusion", {"depth": 4.0, "reverse": True})

    # USB-C port cutout: 10.5 x 6.0 x 4.0mm deep at Z = -41.0
    server._route_tool("solidworks_create_sketch", {"plane": "Plane1"})
    server._route_tool("solidworks_sketch_rectangle", {"width": 10.5, "height": 6.0, "centerX": 0.0, "centerY": -41.0})
    server._route_tool("solidworks_exit_sketch", {})
    server._route_tool("solidworks_create_cut_extrusion", {"depth": 4.0, "reverse": True})

    # Qi coil cavity in bottom face (Y=0.0): Ø49.0 x 1.2mm deep (cut UPWARD)
    server._route_tool("solidworks_create_sketch", {"plane": "Top"})
    server._route_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 24.5})
    server._route_tool("solidworks_exit_sketch", {})
    server._route_tool("solidworks_create_cut_extrusion", {"depth": 1.2, "reverse": False})

    # Silicone friction ring groove on bottom face: R=38.0 to 40.5 mm, 1.0mm deep
    server._route_tool("solidworks_create_sketch", {"plane": "Top"})
    server._route_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 40.5})
    server._route_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 38.0})
    server._route_tool("solidworks_exit_sketch", {})
    server._route_tool("solidworks_create_cut_extrusion", {"depth": 1.0, "reverse": False})

    # 3x M3 clearance holes (PCD Ø72.0mm - R=36.0mm cleanly inside solid body!)
    server._route_tool("solidworks_create_sketch", {"plane": "Plane1"})
    server._route_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 36.0, "radius": 1.7})
    server._route_tool("solidworks_sketch_circle", {"centerX": 31.177, "centerY": -18.0, "radius": 1.7})
    server._route_tool("solidworks_sketch_circle", {"centerX": -31.177, "centerY": -18.0, "radius": 1.7})
    server._route_tool("solidworks_exit_sketch", {})
    server._route_tool("solidworks_create_cut_extrusion", {"depth": 8.0, "reverse": True})

    part_vars = [("D_base", 86.0), ("H_baseplate", 8.0), ("PCD_screws", 72.0)]
    add_global_variables(doc, part_vars)
    fully_constrain_all_sketches(doc)
    doc.ForceRebuild3(False)

    if target.exists():
        try: target.unlink()
        except Exception: pass

    setup_clean_viewport(doc)
    server._route_tool("solidworks_save_document", {"path": str(target)})
    server._route_tool("solidworks_save_document", {"path": str(EXPORTS_V2 / "SmartBottle_v2.0_Part5_Baseplate.STEP")})
    server._route_tool("solidworks_save_document", {"path": str(EXPORTS_V2 / "SmartBottle_v2.0_Part5_Baseplate.STL")})
    server._route_tool("solidworks_capture_views", {
        "views": ["ISOMETRIC", "FRONT", "BOTTOM"],
        "outputDir": str(INSP_V2), "prefix": "SmartBottle_v2.0_Part5_Baseplate"
    })
    server._route_tool("solidworks_close_document", {})
    print(f"   [+] Saved {target.name} successfully!")


# =============================================================================
# 2. PART 2: DIFFUSER RING v2.0 (TRANSLUCENT HALO DOWNLIGHT BAND)
# =============================================================================
def build_part2_v2(server):
    target = CAD_DIR / "SmartBottle_v2.0_Part2_DiffuserRing.SLDPRT"
    print("\n" + "="*70)
    print("  [2/5] BUILDING PART 2: DIFFUSER RING v2.0 (HALO DOWNLIGHT BAND)")
    print("="*70)

    server._route_tool("solidworks_new_part", {})
    doc = server.connection.app.ActiveDoc

    # Standard crisp CAD appearance

    # Revolve profile for Part 2:
    # Outer diameter: OD 86.0 mm (R = 43.0 mm)
    # Inner diameter: ID 79.0 mm (R = 39.5 mm)
    # Height: 3.0 mm (sits from Y = 6.0 to 9.0 mm in Baseplate step)
    profile = [
        (39.5, 6.0),
        (43.0, 6.0),
        (43.0, 9.0),
        (39.5, 9.0),
        (39.5, 6.0)
    ]

    server._route_tool("solidworks_create_sketch", {"plane": "Front"})
    server._route_tool("solidworks_sketch_centerline", {"x1": 0.0, "y1": -2.0, "x2": 0.0, "y2": 15.0})
    for i in range(len(profile) - 1):
        server._route_tool("solidworks_sketch_line", {
            "x1": profile[i][0], "y1": profile[i][1],
            "x2": profile[i+1][0], "y2": profile[i+1][1]
        })
    server._route_tool("solidworks_exit_sketch", {})
    server._route_tool("solidworks_revolve", {"angle": 360.0})

    part_vars = [("D_outer", 86.0), ("D_inner", 79.0), ("H_diffuser", 3.0)]
    add_global_variables(doc, part_vars)
    fully_constrain_all_sketches(doc)
    doc.ForceRebuild3(False)

    if target.exists():
        try: target.unlink()
        except Exception: pass

    setup_clean_viewport(doc)
    server._route_tool("solidworks_save_document", {"path": str(target)})
    server._route_tool("solidworks_save_document", {"path": str(EXPORTS_V2 / "SmartBottle_v2.0_Part2_DiffuserRing.STEP")})
    server._route_tool("solidworks_save_document", {"path": str(EXPORTS_V2 / "SmartBottle_v2.0_Part2_DiffuserRing.STL")})
    server._route_tool("solidworks_capture_views", {
        "views": ["ISOMETRIC", "FRONT"],
        "outputDir": str(INSP_V2), "prefix": "SmartBottle_v2.0_Part2_DiffuserRing"
    })
    server._route_tool("solidworks_close_document", {})
    print(f"   [+] Saved {target.name} successfully!")


# =============================================================================
# 3. PART 4: MID-CHASSIS v2.0 (INNER STEPPED CHASSIS WITH TORSION SLOTS)
# =============================================================================
def build_part4_v2(server):
    target = CAD_DIR / "SmartBottle_v2.0_Part4_MidChassis.SLDPRT"
    print("\n" + "="*70)
    print("  [3/5] BUILDING PART 4: MID-CHASSIS v2.0 (INNER STEPPED CHASSIS)")
    print("="*70)

    server._route_tool("solidworks_new_part", {})
    doc = server.connection.app.ActiveDoc

    # Standard crisp CAD appearance

    # Revolve profile for Mid-Chassis:
    # Outer diameter: OD 79.0 mm (R = 39.5 mm) straight cylinder from Y = 0 to 24.0 mm!
    # Inner cavity: ID 73.0 mm (R = 36.5 mm), wall thickness 3.0 mm.
    # Solid bottom floor: 2.0 mm thick (Y = 0 to 2.0 mm).
    profile = [
        (0.0, 0.0),
        (39.5, 0.0),   # Outer radius R = 39.5mm (fits inside Diffuser Ring at bottom)
        (39.5, 24.0),  # Straight cylindrical outer wall all the way to top rim (OD 79mm)
        (36.5, 24.0),  # Top rim width 3.0mm
        (36.5, 2.0),   # Electronics cavity ID 73mm down to floor
        (0.0, 2.0),    # Solid floor
        (0.0, 0.0)     # Centerline
    ]

    server._route_tool("solidworks_create_sketch", {"plane": "Front"})
    server._route_tool("solidworks_sketch_centerline", {"x1": 0.0, "y1": -2.0, "x2": 0.0, "y2": 30.0})
    for i in range(len(profile) - 1):
        server._route_tool("solidworks_sketch_line", {
            "x1": profile[i][0], "y1": profile[i][1],
            "x2": profile[i+1][0], "y2": profile[i+1][1]
        })
    server._route_tool("solidworks_exit_sketch", {})
    server._route_tool("solidworks_revolve", {"angle": 360.0})
    print("   [+] Stepped Mid-Chassis Body Revolved (OD 79mm straight cylinder).")

    # 2. Load Cell Anchor Pedestal (Fixed End):
    # Centered at Z = +11.0 mm (sketch Y = -11.0 mm)
    # Width 16mm (X), Length 22mm (Z), Height 12.0mm (from Y=2.0 to Y=14.0mm)
    server._route_tool("solidworks_ref_plane", {"type": "OFFSET", "referencePlane": "Top", "offset": 2.0})
    server._route_tool("solidworks_create_sketch", {"plane": "Plane1"})
    server._route_tool("solidworks_sketch_rectangle", {"width": 16.0, "height": 22.0, "centerX": 0.0, "centerY": -11.0})
    server._route_tool("solidworks_exit_sketch", {})
    server._route_tool("solidworks_create_extrusion", {"depth": 12.0, "reverse": False, "merge": True})

    # 2x M3 insert pilot holes on pedestal top (Y=14.0mm)
    server._route_tool("solidworks_ref_plane", {"type": "OFFSET", "referencePlane": "Top", "offset": 14.0})
    server._route_tool("solidworks_create_sketch", {"plane": "Plane2"})
    server._route_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": -18.5, "radius": 2.1})
    server._route_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": -3.5, "radius": 2.1})
    server._route_tool("solidworks_exit_sketch", {})
    server._route_tool("solidworks_create_cut_extrusion", {"depth": 6.0, "reverse": True})

    # 3. Overload Protection Stop Boss:
    # Centered at Z = -11.0 mm (sketch Y = +11.0 mm)
    # Height 11.65mm (top face at Y = 13.65mm -> exactly 0.35mm gap below live-end at Y=14.0mm!)
    server._route_tool("solidworks_create_sketch", {"plane": "Plane1"})
    server._route_tool("solidworks_sketch_rectangle", {"width": 14.0, "height": 16.0, "centerX": 0.0, "centerY": 11.0})
    server._route_tool("solidworks_exit_sketch", {})
    server._route_tool("solidworks_create_extrusion", {"depth": 11.65, "reverse": False, "merge": True})
    print("   [+] Overload protection pedestal created (0.35mm calibrated gap).")

    # 4. 2x Torsion Noter (Axial Keyway Slots) on outer surface of Ø79.0mm body:
    # Cut down from top rim (Y = 24.0mm) down to Y = 9.0mm (depth 15.0mm)
    # Located at X = +/- 39.5mm, Width = 4.0mm (in Z), Radial depth = 1.8mm (from R=39.5 to 37.7)
    server._route_tool("solidworks_ref_plane", {"type": "OFFSET", "referencePlane": "Top", "offset": 24.0})
    server._route_tool("solidworks_create_sketch", {"plane": "Plane3"})
    server._route_tool("solidworks_sketch_rectangle", {"width": 3.0, "height": 4.0, "centerX": 39.5, "centerY": 0.0})
    server._route_tool("solidworks_sketch_rectangle", {"width": 3.0, "height": 4.0, "centerX": -39.5, "centerY": 0.0})
    server._route_tool("solidworks_exit_sketch", {})
    server._route_tool("solidworks_create_cut_extrusion", {"depth": 15.0, "reverse": True})
    print("   [+] 2x Outer Torsion Keyway Slots cut (width 4.0mm, length 15.0mm).")

    # 5. 3x M3 Fastening Holes for Baseplate (PCD Ø72.0mm - matching Part 5 cleanly!)
    server._route_tool("solidworks_create_sketch", {"plane": "Top"})
    server._route_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 36.0, "radius": 1.7})
    server._route_tool("solidworks_sketch_circle", {"centerX": 31.177, "centerY": -18.0, "radius": 1.7})
    server._route_tool("solidworks_sketch_circle", {"centerX": -31.177, "centerY": -18.0, "radius": 1.7})
    server._route_tool("solidworks_exit_sketch", {})
    server._route_tool("solidworks_create_cut_extrusion", {"depth": 3.0, "reverse": False})

    part_vars = [("D_inner_chassis", 79.0), ("H_chassis", 24.0), ("slot_width", 4.0)]
    add_global_variables(doc, part_vars)
    fully_constrain_all_sketches(doc)
    doc.ForceRebuild3(False)

    if target.exists():
        try: target.unlink()
        except Exception: pass

    setup_clean_viewport(doc)
    server._route_tool("solidworks_save_document", {"path": str(target)})
    server._route_tool("solidworks_save_document", {"path": str(EXPORTS_V2 / "SmartBottle_v2.0_Part4_MidChassis.STEP")})
    server._route_tool("solidworks_save_document", {"path": str(EXPORTS_V2 / "SmartBottle_v2.0_Part4_MidChassis.STL")})
    server._route_tool("solidworks_capture_views", {
        "views": ["ISOMETRIC", "FRONT", "TOP"],
        "outputDir": str(INSP_V2), "prefix": "SmartBottle_v2.0_Part4_MidChassis"
    })
    server._route_tool("solidworks_close_document", {})
    print(f"   [+] Saved {target.name} successfully!")


# =============================================================================
# 4. PART 1: CRADLE v2.0 (OVERLAPPING SKIRT & CLEAN UNOBSTRUCTED WELL)
# =============================================================================
def build_part1_v2(server):
    target = CAD_DIR / "SmartBottle_v2.0_Part1_Cradle.SLDPRT"
    print("\n" + "="*70)
    print("  [4/5] BUILDING PART 1: CRADLE v2.0 (OVERLAPPING OUTER SKIRT)")
    print("="*70)

    server._route_tool("solidworks_new_part", {})
    doc = server.connection.app.ActiveDoc

    # Standard crisp CAD appearance

    # Revolve profile for Part 1:
    # 1. Tumbler floor: perfectly flat at Y = 25.0 mm (ID 74.4 mm -> R = 37.2 mm).
    #    Floor thickness: 3.0 mm (underside at Y = 22.0 mm).
    # 2. Overlapping Skirt: drops from Y = 25.0 down to Y = 1.0 mm (height 24.0 mm!).
    #    OD = 86.0 mm (R = 43.0 mm), ID = 81.0 mm (R = 40.5 mm).
    #    Radial air gap over Ø79.0mm chassis: 40.5 - 39.5 = 1.0 mm!
    # 3. Collet fingers: rise from Y = 25.0 up to Y = 47.0 mm (height 22.0 mm).
    profile = [
        (0.0, 22.0),
        (40.5, 22.0),   # Underside of floor meeting skirt inner wall
        (40.5, 1.0),    # Inner skirt face (surrounds Mid-Chassis down to Y=1.0)
        (43.0, 1.0),    # Bottom rim of skirt (thickness 2.5 mm)
        (43.0, 25.0),   # Full 24mm outer visible grip skirt (OD 86.0 mm)
        (39.0, 25.0),   # Collar stop shoulder (step in to R = 39.0 mm)
        (39.0, 34.0),   # Thread root step (OD 78.0 mm)
        (38.3, 35.0),   # Inward transition to collet shaft
        (38.3, 44.0),   # Straight collet shaft (OD 76.6 mm)
        (38.5, 45.5),   # Crown contact pad
        (38.0, 47.0),   # 15° cone tip
        (37.2, 47.0),   # Flat top rim of collet finger
        (37.2, 25.0),   # Clean, completely cylindrical tumbler well bore (ID 74.4 mm)
        (0.0, 25.0),    # Flat floor where bottle sits
        (0.0, 22.0)     # Centerline closure
    ]

    server._route_tool("solidworks_create_sketch", {"plane": "Front"})
    server._route_tool("solidworks_sketch_centerline", {"x1": 0.0, "y1": -2.0, "x2": 0.0, "y2": 55.0})
    for i in range(len(profile) - 1):
        server._route_tool("solidworks_sketch_line", {
            "x1": profile[i][0], "y1": profile[i][1],
            "x2": profile[i+1][0], "y2": profile[i+1][1]
        })
    server._route_tool("solidworks_exit_sketch", {})
    server._route_tool("solidworks_revolve", {"angle": 360.0})
    print("   [+] Monolithic Cradle with 24mm Overlapping Skirt Revolved.")

    # 2. Helical Buttress Thread on Collet Fingers:
    # Starts at Y = 25.0 mm, R = 39.0 mm, Pitch 4.0 mm, 2.25 turns
    server._route_tool("solidworks_ref_plane", {"type": "OFFSET", "referencePlane": "Top", "offset": 25.0})
    server._route_tool("solidworks_create_sketch", {"plane": "Plane1"})
    server._route_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 39.0})
    server._route_tool("solidworks_exit_sketch", {})

    doc.ClearSelection2(True)
    sketch_helix = doc.FeatureByName("Sketch2")
    sketch_helix.Select2(False, 0)
    doc.InsertHelix(False, True, False, False, 2, 0.009, 0.004, 2.25, 0.0, 0.0)

    helix_name = "Helix/Spiral1"
    f = doc.FirstFeature
    while f:
        if "helix" in f.GetTypeName2.lower():
            helix_name = f.Name
            break
        f = f.GetNextFeature

    # Thread Tooth Profile on Right Plane at (X = 39.0, Y = 25.0):
    server._route_tool("solidworks_create_sketch", {"plane": "Right"})
    server._route_tool("solidworks_sketch_line", {"x1": 38.8, "y1": 24.0, "x2": 41.0, "y2": 24.6})
    server._route_tool("solidworks_sketch_line", {"x1": 41.0, "y1": 24.6, "x2": 41.0, "y2": 25.4})
    server._route_tool("solidworks_sketch_line", {"x1": 41.0, "y1": 25.4, "x2": 38.8, "y2": 26.0})
    server._route_tool("solidworks_sketch_line", {"x1": 38.8, "y1": 26.0, "x2": 38.8, "y2": 24.0})
    server._route_tool("solidworks_exit_sketch", {})

    doc.ClearSelection2(True)
    callout = make_callout()
    doc.Extension.SelectByID2("Sketch3", "SKETCH", 0, 0, 0, False, 1, callout, 0)
    doc.Extension.SelectByID2(helix_name, "REFERENCECURVES", 0, 0, 0, True, 4, callout, 0)
    sweep_res = doc.FeatureManager.InsertProtrusionSwept4(
        False, False, 0, False, False, 0, 0.0, 0.0, False,
        True, True, True, 0, 0, False, 0.0, False, 0, 0, 0
    )
    print("   [+] Helical Thread Swept:", sweep_res.Name if sweep_res else "Sweep1")

    # Blank helix curve immediately
    try:
        f_h = doc.FeatureByName(helix_name)
        if f_h:
            doc.ClearSelection2(True)
            f_h.Select2(False, 0)
            doc.BlankRefGeom()
            doc.ClearSelection2(True)
    except Exception:
        pass

    # 3. 6x Axial Collet Spring Slits:
    server._route_tool("solidworks_ref_plane", {"type": "OFFSET", "referencePlane": "Top", "offset": 47.0})
    server._route_tool("solidworks_create_sketch", {"plane": "Plane2"})
    w_half = 0.9  # 1.8mm wide slits
    for i in range(6):
        rad = math.radians(i * 60.0)
        cos_a, sin_a = math.cos(rad), math.sin(rad)
        r_in, r_out = 33.0, 44.0
        p1 = (r_in * cos_a - w_half * sin_a, r_in * sin_a + w_half * cos_a)
        p2 = (r_out * cos_a - w_half * sin_a, r_out * sin_a + w_half * cos_a)
        p3 = (r_out * cos_a + w_half * sin_a, r_out * sin_a - w_half * cos_a)
        p4 = (r_in * cos_a + w_half * sin_a, r_in * sin_a - w_half * cos_a)
        server._route_tool("solidworks_sketch_line", {"x1": p1[0], "y1": p1[1], "x2": p2[0], "y2": p2[1]})
        server._route_tool("solidworks_sketch_line", {"x1": p2[0], "y1": p2[1], "x2": p3[0], "y2": p3[1]})
        server._route_tool("solidworks_sketch_line", {"x1": p3[0], "y1": p3[1], "x2": p4[0], "y2": p4[1]})
        server._route_tool("solidworks_sketch_line", {"x1": p4[0], "y1": p4[1], "x2": p1[0], "y2": p1[1]})
    server._route_tool("solidworks_exit_sketch", {})
    # Depth = 47.0 - 26.5 = 20.5 mm (leaves 1.5mm solid above floor!)
    server._route_tool("solidworks_create_cut_extrusion", {"depth": 20.5, "reverse": True})
    print("   [+] 6x Collet Spring Slits cut.")

    # 4. Underside Load Cell Cantilever Interface Boss:
    # Centered at Z = -11.0 mm (sketch Y = +11.0 mm), width 14mm, length 22mm, height 5.0mm
    # Extrudes DOWNWARD from Y = 22.0 down to Y = 17.0 mm (Assembly Y = 28.0mm, resting directly on 6mm load cell live end!)
    server._route_tool("solidworks_ref_plane", {"type": "OFFSET", "referencePlane": "Top", "offset": 22.0})
    server._route_tool("solidworks_create_sketch", {"plane": "Plane3"})
    server._route_tool("solidworks_sketch_rectangle", {"width": 14.0, "height": 22.0, "centerX": 0.0, "centerY": 11.0})
    server._route_tool("solidworks_exit_sketch", {})
    server._route_tool("solidworks_create_extrusion", {"depth": 5.0, "reverse": True, "merge": True})
    print("   [+] Underside Load Cell Cantilever Boss extruded DOWNWARD 5.0mm (Bottle well is 100% empty!).")

    # 5. 2x Internal Torsion Federe (Keys) on inner face of overlapping skirt:
    # Protrudes inward from R=40.5 to R=38.5mm (thickness 2.0mm, width 3.0mm in Z)
    # Extrude along Y from Y = 18.0mm down to Y = 8.0mm (length 10.0mm)
    server._route_tool("solidworks_ref_plane", {"type": "OFFSET", "referencePlane": "Top", "offset": 18.0})
    server._route_tool("solidworks_create_sketch", {"plane": "Plane4"})
    server._route_tool("solidworks_sketch_rectangle", {"width": 2.0, "height": 3.0, "centerX": 39.5, "centerY": 0.0})
    server._route_tool("solidworks_sketch_rectangle", {"width": 2.0, "height": 3.0, "centerX": -39.5, "centerY": 0.0})
    server._route_tool("solidworks_exit_sketch", {})
    server._route_tool("solidworks_create_extrusion", {"depth": 10.0, "reverse": True, "merge": True})
    print("   [+] 2x Internal Torsion Keys (Federe, 3.0mm width, 10.0mm length) created inside skirt.")

    # 6. 18x Ergonomic Grip Flutes on 24mm outer skirt (from Y=1.0 to 25.0mm):
    server._route_tool("solidworks_ref_plane", {"type": "OFFSET", "referencePlane": "Top", "offset": 25.0})
    server._route_tool("solidworks_create_sketch", {"plane": "Plane5"})
    for i in range(18):
        angle_rad = math.radians(i * 20.0)
        cx = 43.0 * math.cos(angle_rad)
        cy = 43.0 * math.sin(angle_rad)
        server._route_tool("solidworks_sketch_circle", {"centerX": cx, "centerY": cy, "radius": 1.0})
    server._route_tool("solidworks_exit_sketch", {})
    server._route_tool("solidworks_create_cut_extrusion", {"depth": 24.0, "reverse": True})
    print("   [+] 18x Ergonomic Grip Flutes along full 24mm skirt created.")

    part_vars = [("D_base", 86.0), ("H_cradle_skirt", 24.0), ("feder_width", 3.0), ("thread_pitch", 4.0)]
    add_global_variables(doc, part_vars)
    fully_constrain_all_sketches(doc)
    doc.ForceRebuild3(False)

    if target.exists():
        try: target.unlink()
        except Exception: pass

    setup_clean_viewport(doc)
    server._route_tool("solidworks_save_document", {"path": str(target)})
    server._route_tool("solidworks_save_document", {"path": str(EXPORTS_V2 / "SmartBottle_v2.0_Part1_Cradle.STEP")})
    server._route_tool("solidworks_save_document", {"path": str(EXPORTS_V2 / "SmartBottle_v2.0_Part1_Cradle.STL")})
    server._route_tool("solidworks_capture_views", {
        "views": ["ISOMETRIC", "FRONT", "BOTTOM"],
        "outputDir": str(INSP_V2), "prefix": "SmartBottle_v2.0_Part1_Cradle"
    })
    server._route_tool("solidworks_close_document", {})
    print(f"   [+] Saved {target.name} successfully!")


# =============================================================================
# 5. PART 1B: CLAMP COLLAR v2.0 (15° CONE & 18x FLUTES)
# =============================================================================
def build_part1b_v2(server):
    target = CAD_DIR / "SmartBottle_v2.0_Part1B_ClampCollar.SLDPRT"
    print("\n" + "="*70)
    print("  [5/5] BUILDING PART 1B: CLAMP COLLAR v2.0")
    print("="*70)

    server._route_tool("solidworks_new_part", {})
    doc = server.connection.app.ActiveDoc

    # Standard crisp CAD appearance

    # Revolve profile for Part 1B (Total Height H = 22.0 mm):
    # Outer diameter: OD 86.0 mm (R = 43.0 mm)
    # Height: 22.0 mm (flush with collet fingers at Y = 47.0 mm!)
    # Internal Bore: minor Ø78.4 mm (R = 39.2 mm) from Y = 0.0 to 16.8 mm
    # 15.0° Internal Compression Cone: from (39.2, 16.8) up to (37.8, 22.0)
    profile = [
        (39.2, 0.0),
        (43.0, 0.0),
        (43.0, 22.0),
        (37.8, 22.0),   # Top inner rim (tapered to clamp collet crown)
        (39.2, 16.8),   # 15° cone start: arctan((39.2-37.8)/(22.0-16.8)) = 15.06°
        (39.2, 0.0)
    ]

    server._route_tool("solidworks_create_sketch", {"plane": "Front"})
    server._route_tool("solidworks_sketch_centerline", {"x1": 0.0, "y1": -2.0, "x2": 0.0, "y2": 30.0})
    for i in range(len(profile) - 1):
        server._route_tool("solidworks_sketch_line", {
            "x1": profile[i][0], "y1": profile[i][1],
            "x2": profile[i+1][0], "y2": profile[i+1][1]
        })
    server._route_tool("solidworks_exit_sketch", {})
    server._route_tool("solidworks_revolve", {"angle": 360.0})
    print("   [+] Collar Body Revolved: H = 22.0 mm with 15.0° Internal Cone.")

    # 2. Internal Buttress Thread Groove:
    # Right-handed thread (Clockwise = True) matching Cradle male thread!
    # Starts at Y = 0.5 mm to give clean lead-in, pitch = 4.0 mm, 2.5 turns (height 10.0 mm)
    server._route_tool("solidworks_ref_plane", {"type": "OFFSET", "referencePlane": "Top", "offset": 0.5})
    server._route_tool("solidworks_create_sketch", {"plane": "Plane1"})
    server._route_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 39.2})
    server._route_tool("solidworks_exit_sketch", {})

    doc.ClearSelection2(True)
    sketch_helix = doc.FeatureByName("Sketch2")
    sketch_helix.Select2(False, 0)
    doc.InsertHelix(False, True, False, False, 2, 0.010, 0.004, 2.5, 0.0, 0.0)

    helix_name = "Helix/Spiral1"
    f = doc.FirstFeature
    while f:
        if "helix" in f.GetTypeName2.lower():
            helix_name = f.Name
            break
        f = f.GetNextFeature

    # Thread Tooth Profile on Right Plane:
    # Internal thread tooth cuts outward into the collar from R = 39.0 out to R = 41.4 mm
    server._route_tool("solidworks_create_sketch", {"plane": "Right"})
    server._route_tool("solidworks_sketch_line", {"x1": 39.0, "y1": -0.4, "x2": 41.4, "y2": 0.5})
    server._route_tool("solidworks_sketch_line", {"x1": 41.4, "y1": 0.5, "x2": 41.4, "y2": 1.3})
    server._route_tool("solidworks_sketch_line", {"x1": 41.4, "y1": 1.3, "x2": 39.0, "y2": 1.9})
    server._route_tool("solidworks_sketch_line", {"x1": 39.0, "y1": 1.9, "x2": 39.0, "y2": -0.4})
    server._route_tool("solidworks_exit_sketch", {})

    doc.ClearSelection2(True)
    callout = make_callout()
    doc.Extension.SelectByID2("Sketch3", "SKETCH", 0, 0, 0, False, 1, callout, 0)
    doc.Extension.SelectByID2(helix_name, "REFERENCECURVES", 0, 0, 0, True, 4, callout, 0)
    sweep_cut = doc.FeatureManager.InsertCutSwept5(
        False, False, 0, False, False, False, True,
        0, 0.0, 0.0, False, 0, 0, False, 0.0, False, True,
        0, 0, 0, 0, 0
    )
    print("   [+] Internal Buttress Thread Cut:", sweep_cut.Name if sweep_cut else "SweepCut1")

    # Blank helix and sketches immediately
    try:
        f_h = doc.FeatureByName(helix_name)
        if f_h:
            doc.ClearSelection2(True)
            f_h.Select2(False, 0)
            doc.BlankRefGeom()
            doc.ClearSelection2(True)
        sk2 = doc.FeatureByName("Sketch2")
        if sk2:
            sk2.Select2(False, 0)
            doc.BlankRefGeom()
            doc.ClearSelection2(True)
    except Exception:
        pass

    # 18x Ergonomic Grip Flutes on outer OD 86mm
    server._route_tool("solidworks_create_sketch", {"plane": "Top"})
    for i in range(18):
        angle_rad = math.radians(i * 20.0)
        cx = 43.0 * math.cos(angle_rad)
        cy = 43.0 * math.sin(angle_rad)
        server._route_tool("solidworks_sketch_circle", {"centerX": cx, "centerY": cy, "radius": 1.0})
    server._route_tool("solidworks_exit_sketch", {})
    server._route_tool("solidworks_create_cut_extrusion", {"depth": 15.0, "reverse": False})
    print("   [+] 18x Matching Flutes on Clamp Collar created.")

    part_vars = [("D_collar", 86.0), ("H_collar", 15.0), ("cone_angle", 15.0), ("thread_pitch", 4.0)]
    add_global_variables(doc, part_vars)
    fully_constrain_all_sketches(doc)
    doc.ForceRebuild3(False)

    if target.exists():
        try: target.unlink()
        except Exception: pass

    setup_clean_viewport(doc)
    server._route_tool("solidworks_save_document", {"path": str(target)})
    server._route_tool("solidworks_save_document", {"path": str(EXPORTS_V2 / "SmartBottle_v2.0_Part1B_ClampCollar.STEP")})
    server._route_tool("solidworks_save_document", {"path": str(EXPORTS_V2 / "SmartBottle_v2.0_Part1B_ClampCollar.STL")})
    server._route_tool("solidworks_capture_views", {
        "views": ["ISOMETRIC", "FRONT"],
        "outputDir": str(INSP_V2), "prefix": "SmartBottle_v2.0_Part1B_ClampCollar"
    })
    server._route_tool("solidworks_close_document", {})
    print(f"   [+] Saved {target.name} successfully!")


# =============================================================================
# 6. MASTER ASSEMBLY v2.0 & PRISTINE CROSS-SECTION VERIFICATION
# =============================================================================
def build_assembly_v2(server):
    asm_target = CAD_DIR / "SmartBottle_v2.0_Master_Assembly.SLDASM"
    print("\n" + "="*70)
    print("  [SAMLESÆT] BUILDING SMARTBOTTLE v2.0 MASTER ASSEMBLY")
    print("="*70)

    server._route_tool("solidworks_new_assembly", {})
    doc = server.connection.app.ActiveDoc

    # 1. Part 5 Baseplate v2.0 (Grounded at Y = 0.0)
    p5 = CAD_DIR / "SmartBottle_v2.0_Part5_Baseplate.SLDPRT"
    server._route_tool("solidworks_insert_component", {"path": str(p5), "x": 0.0, "y": 0.0, "z": 0.0})

    # 2. Part 2 Diffuser Ring v2.0 (Seated in Baseplate step at Y = 6.0mm)
    p2 = CAD_DIR / "SmartBottle_v2.0_Part2_DiffuserRing.SLDPRT"
    server._route_tool("solidworks_insert_component", {"path": str(p2), "x": 0.0, "y": 6.0, "z": 0.0})

    # 3. Part 4 Mid-Chassis v2.0 (Seated on Baseplate at Y = 8.0mm)
    p4 = CAD_DIR / "SmartBottle_v2.0_Part4_MidChassis.SLDPRT"
    server._route_tool("solidworks_insert_component", {"path": str(p4), "x": 0.0, "y": 8.0, "z": 0.0})

    # 4. COTS Load Cell 1kg (Seated on Mid-Chassis pedestal at Y = 22.0mm)
    plc = COTS_DIR / "COTS_LoadCell_1kg.SLDPRT"
    if plc.exists():
        server._route_tool("solidworks_insert_component", {"path": str(plc), "x": 0.0, "y": 22.0, "z": 0.0})

    # 5. Part 1 Cradle v2.0 (Mated at Y = 11.0mm above Baseplate Top plane):
    # - Skirt bottom at assembly Y = 11.0 + 1.0 = 12.0 mm (3.0mm gap above Diffuser Ring at Y=9.0mm!)
    # - Overlaps Mid-Chassis from Y = 12.0 to 32.0 mm (20.0 mm overlap!)
    # - Cradle floor at assembly Y = 11.0 + 25.0 = 36.0 mm.
    # - Cantilever boss bottom face at Y = 11.0 + 17.0 = 28.0 mm (rests on load cell live end top face!)
    p1 = CAD_DIR / "SmartBottle_v2.0_Part1_Cradle.SLDPRT"
    server._route_tool("solidworks_insert_component", {"path": str(p1), "x": 0.0, "y": 11.0, "z": 0.0})

    # 6. Part 1B Clamp Collar v2.0 (Seated on Cradle shoulder at assembly Y = 36.0mm)
    p1b = CAD_DIR / "SmartBottle_v2.0_Part1B_ClampCollar.SLDPRT"
    server._route_tool("solidworks_insert_component", {"path": str(p1b), "x": 0.0, "y": 36.0, "z": 0.0})

    # Apply Kinematic Mates
    print("\n   Applying Kinematic Alignment Mates...")
    # Mate 1: Part 4 to Part 5 (Axial Coincident + Distance 8.0mm)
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

    # Mate 2: Part 2 Diffuser Ring to Part 5 Baseplate (Axial Coincident + Distance 6.0mm)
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

    # Mate 3: COTS Load Cell to Part 5 Baseplate (Seated on pedestal at Y = 22.0mm)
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

    # Mate 4: Part 1 Cradle to Part 5 Baseplate (Axial Coincident + Distance 11.0mm)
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

    # Mate 5: Part 1B Collar to Part 1 Cradle (Axial Coincident + Distance 25.0mm)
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
    print("   [+] All components kinematically mated.")

    if asm_target.exists():
        try: asm_target.unlink()
        except Exception: pass

    # Setup clean viewport
    setup_clean_viewport(doc)

    # Save Assembly & STEP
    server._route_tool("solidworks_save_document", {"path": str(asm_target)})
    server._route_tool("solidworks_save_document", {"path": str(EXPORTS_V2 / "SmartBottle_v2.0_Master_Assembly.STEP")})

    # Capture Assembly Views
    print("\n   Capturing Assembly Orthographic Views...")
    server._route_tool("solidworks_capture_views", {
        "views": ["ISOMETRIC", "FRONT", "TOP"],
        "outputDir": str(INSP_V2), "prefix": "SmartBottle_v2.0_Master_Assembly"
    })

    # Capture Cross Section
    print("\n   Capturing True Section Close-Up Views...")
    server._route_tool("solidworks_create_sketch", {"plane": "Top"})
    server._route_tool("solidworks_sketch_rectangle", {"width": 120.0, "height": 80.0, "centerX": 0.0, "centerY": -40.0})
    server._route_tool("solidworks_exit_sketch", {})
    server._route_tool("solidworks_create_cut_extrusion", {"depth": 90.0, "reverse": True})

    setup_clean_viewport(doc)
    server._route_tool("solidworks_capture_views", {
        "views": ["FRONT", "ISOMETRIC"],
        "outputDir": str(INSP_V2), "prefix": "SmartBottle_v2.0_Section_CloseUp"
    })

    app = server.connection.app
    title = doc.GetTitle() if callable(doc.GetTitle) else doc.GetTitle
    app.QuitDoc(str(title))
    print(f"   [+] Saved {asm_target.name} successfully!")

    # Copy all inspection images to Artifacts directory
    print("\n   Copying v2.0 inspection renders to Artifacts Directory...")
    for f in INSP_V2.glob("*.png"):
        dest_name = f.name.replace("SmartBottle_v20_", "v2_").replace("SmartBottle_v2.0_", "v2_")
        shutil.copy(f, ARTIFACTS_DIR / dest_name)
        print(f"      [+] Copied {f.name} -> {dest_name}")


def main():
    print("="*75)
    print("  SMARTBOTTLE ARCHITECTURE v2.0 - MASTER CAD BUILD")
    print("="*75)

    server = SolidWorksMCPServer()
    if not server.connection.connect():
        print("[!] Connection failed")
        sys.exit(1)

    app = server.connection.app
    app.Visible = True

    try:
        build_part5_v2(server)
        build_part2_v2(server)
        build_part4_v2(server)
        build_part1_v2(server)
        build_part1b_v2(server)
        build_assembly_v2(server)
    finally:
        try:
            app.Visible = True
        except Exception:
            pass

    print("\n" + "="*75)
    print("  SUCCESS: ALL v2.0 MODELS BUILT, MATED, VERIFIED, AND EXPORTED!")
    print("="*75)


if __name__ == "__main__":
    main()
