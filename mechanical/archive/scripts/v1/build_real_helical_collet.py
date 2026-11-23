#!/usr/bin/env python3
"""
build_real_helical_collet.py — Real Physical 3D Helical Thread Implementation
=============================================================================
Builds:
1. SmartBottle_Part1_Cradle.SLDPRT with real continuous helical thread (Pitch 4.0mm, 2.5 turns)
   cut by 6x compliant collet fingers.
2. SmartBottle_Part1B_ClampCollar.SLDPRT with matching internal helical thread groove.
"""

import sys
import math
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')

SW_MCP_APP = r"C:\Users\poulv\AppData\Local\SolidWorksMCP\app"
if SW_MCP_APP not in sys.path:
    sys.path.append(SW_MCP_APP)

from server import SolidWorksMCPServer
from solidworks.selection_helpers import make_callout

CAD_MODELS_DIR = Path(r"C:\Sunshine\Semestre\5. semester (Efteraar 2026 - SKKU)\EQI2008 Engineering Design\03 Projekter & Eget Arbejde\SmartBottle\mechanical\cad_models")
INSPECTION_DIR = CAD_MODELS_DIR / "exports" / "inspection"
EXPORTS_DIR = CAD_MODELS_DIR / "exports"


def build_real_threaded_cradle(server):
    target = CAD_MODELS_DIR / "SmartBottle_Part1_Cradle.SLDPRT"
    print("\n" + "="*60)
    print("  BUILDING PART 1: CRADLE WITH REAL HELICAL SCREW THREAD")
    print("="*60)

    server._route_tool("solidworks_new_part", {})
    doc = server.connection.app.ActiveDoc

    # 1. Base Revolve Body (Smooth cylinder profile WITHOUT concentric flanges)
    server._route_tool("solidworks_create_sketch", {"plane": "Front"})
    server._route_tool("solidworks_sketch_centerline", {"x1": 0.0, "y1": -5.0, "x2": 0.0, "y2": 30.0})

    profile = [
        (0.0, 0.0),       # P0: Center bottom
        (43.0, 0.0),      # P1: Outer base bottom
        (43.0, 6.0),      # P2: Shoulder top (collar seat)
        (39.2, 6.0),      # P3: Cylindrical thread root (R = 39.2 mm, Ø78.4 mm)
        (39.2, 14.5),     # P4: Thread cylinder top
        (38.2, 15.0),     # P5: Conical ramp start
        (38.6, 21.0),     # P6: Conical wedge peak
        (38.0, 24.0),     # P7: Top outer rim
        (37.1, 24.0),     # P8: Top inner rim (flat top rim width 0.9mm)
        (37.1, 6.0),      # P9: Well floor corner (solid watertight floor!)
        (0.0, 6.0),       # P10: Center well floor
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
    server._route_tool("solidworks_revolve", {"angle": 360.0})
    print("   [+] Smooth body revolved.")

    # 2. Real Helical Thread:
    # Sketch circle for helix on plane at Y = 6.0 mm (shoulder)
    server._route_tool("solidworks_ref_plane", {"type": "OFFSET", "referencePlane": "Top", "offset": 6.0})
    server._route_tool("solidworks_create_sketch", {"plane": "Plane1"})
    server._route_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 39.2})
    server._route_tool("solidworks_exit_sketch", {})

    doc.ClearSelection2(True)
    sketch_helix = doc.FeatureByName("Sketch2")
    sketch_helix.Select2(False, 0)

    # InsertHelix: Height 8.0mm, Pitch 4.0mm, 2.0 revolutions, startAngle = 0.0 rad
    doc.InsertHelix(
        False,       # Reversed (upwards in +Y)
        True,        # Clockwised
        False,       # Tapered
        False,       # Outward
        2,           # Helixdef (Height and Pitch)
        0.008,       # Height (8mm, from Y=6.0 to Y=14.0)
        0.004,       # Pitch (4mm)
        2.0,         # Revolution (2 full turns)
        0.0,         # TaperAngle
        0.0          # Startangle (0.0 rad, on Right plane where X=39.2, Z=0)
    )

    # Find helix feature name
    helix_name = "Helix/Spiral1"
    f = doc.FirstFeature
    while f:
        if "helix" in f.GetTypeName2.lower():
            helix_name = f.Name
            break
        f = f.GetNextFeature
    print(f"   [+] Helix created: {helix_name}")

    # 3. Thread cross-section profile on Right plane at (X = 39.2, Y = 6.0):
    server._route_tool("solidworks_create_sketch", {"plane": "Right"})
    # Trapezoidal buttress profile:
    # Base: from (39.0, 5.0) to (39.0, 7.0) (starts slightly inside cylinder for robust merge)
    # Crest: from (40.4, 5.5) to (40.4, 6.5) (crest height 1.2mm, 45° flank)
    server._route_tool("solidworks_sketch_line", {"x1": 39.0, "y1": 5.0, "x2": 40.4, "y2": 5.6})
    server._route_tool("solidworks_sketch_line", {"x1": 40.4, "y1": 5.6, "x2": 40.4, "y2": 6.4})
    server._route_tool("solidworks_sketch_line", {"x1": 40.4, "y1": 6.4, "x2": 39.0, "y2": 7.0})
    server._route_tool("solidworks_sketch_line", {"x1": 39.0, "y1": 7.0, "x2": 39.0, "y2": 5.0})
    server._route_tool("solidworks_exit_sketch", {})

    # Sweep along helix
    doc.ClearSelection2(True)
    callout = make_callout()
    doc.Extension.SelectByID2("Sketch3", "SKETCH", 0, 0, 0, False, 1, callout, 0)
    doc.Extension.SelectByID2(helix_name, "REFERENCECURVES", 0, 0, 0, True, 4, callout, 0)

    sweep_res = doc.FeatureManager.InsertProtrusionSwept4(
        False, False, 0, False, False, 0, 0.0, 0.0, False,
        True, True, True, 0, 0, False, 0.0, False, 0, 0, 0
    )
    print("   [+] Real Helical Thread Swept:", sweep_res.Name if sweep_res else "Failed")

    # 4. 6x Axial Relief Slits to create the 6 Compliant Collet Fingers:
    server._route_tool("solidworks_ref_plane", {"type": "OFFSET", "referencePlane": "Top", "offset": 24.0})
    server._route_tool("solidworks_create_sketch", {"plane": "Plane2"})
    w_half = 0.8
    for i in range(6):
        angle_deg = i * 60.0
        rad = math.radians(angle_deg)
        cos_a = math.cos(rad)
        sin_a = math.sin(rad)
        r_in = 35.0
        r_out = 42.0
        p1 = (r_in * cos_a - w_half * sin_a, r_in * sin_a + w_half * cos_a)
        p2 = (r_out * cos_a - w_half * sin_a, r_out * sin_a + w_half * cos_a)
        p3 = (r_out * cos_a + w_half * sin_a, r_out * sin_a - w_half * cos_a)
        p4 = (r_in * cos_a + w_half * sin_a, r_in * sin_a - w_half * cos_a)
        server._route_tool("solidworks_sketch_line", {"x1": p1[0], "y1": p1[1], "x2": p2[0], "y2": p2[1]})
        server._route_tool("solidworks_sketch_line", {"x1": p2[0], "y1": p2[1], "x2": p3[0], "y2": p3[1]})
        server._route_tool("solidworks_sketch_line", {"x1": p3[0], "y1": p3[1], "x2": p4[0], "y2": p4[1]})
        server._route_tool("solidworks_sketch_line", {"x1": p4[0], "y1": p4[1], "x2": p1[0], "y2": p1[1]})

    server._route_tool("solidworks_exit_sketch", {})
    server._route_tool("solidworks_create_cut_extrusion", {"depth": 16.5})
    print("   [+] 6x Collet Slits cut through thread and wall.")

    # 5. Downward Labyrinth Skirt (OD 86 mm, ID 83 mm, drops 4.0 mm to Y = -4.0 mm)
    server._route_tool("solidworks_create_sketch", {"plane": "Top"})
    server._route_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 43.0})
    server._route_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 41.5})
    server._route_tool("solidworks_exit_sketch", {})
    server._route_tool("solidworks_create_extrusion", {"depth": 4.0, "reverse": True, "merge": True})

    # 6. Underside Optical Recess (ID 72 mm to OD 83 mm, depth 3.2 mm)
    server._route_tool("solidworks_create_sketch", {"plane": "Top"})
    server._route_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 41.5})
    server._route_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 36.0})
    server._route_tool("solidworks_exit_sketch", {})
    server._route_tool("solidworks_create_cut_extrusion", {"depth": 3.2, "reverse": False})

    # 7. Underside Load Cell Cantilever Interface Boss (14 x 22 x 2.5 mm @ Z = -11.0 mm)
    server._route_tool("solidworks_create_sketch", {"plane": "Top"})
    server._route_tool("solidworks_sketch_rectangle", {"width": 14.0, "height": 22.0, "centerX": 0.0, "centerY": -11.0})
    server._route_tool("solidworks_exit_sketch", {})
    server._route_tool("solidworks_create_extrusion", {"depth": 2.5, "reverse": True, "merge": True})

    # 8. Underside M3 blind holes (2x Ø3.0mm x 2.0mm deep @ 15mm pitch)
    server._route_tool("solidworks_create_sketch", {"plane": "Top"})
    server._route_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": -18.5, "radius": 1.5})
    server._route_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": -3.5, "radius": 1.5})
    server._route_tool("solidworks_exit_sketch", {})
    server._route_tool("solidworks_create_cut_extrusion", {"depth": 2.0, "reverse": False})

    # 9. 2x Torsion Limit Stop Lugs on underside of skirt (at X = +/- 41.0 mm)
    server._route_tool("solidworks_create_sketch", {"plane": "Top"})
    server._route_tool("solidworks_sketch_rectangle", {"width": 2.0, "height": 5.0, "centerX": 41.0, "centerY": 0.0})
    server._route_tool("solidworks_sketch_rectangle", {"width": 2.0, "height": 5.0, "centerX": -41.0, "centerY": 0.0})
    server._route_tool("solidworks_exit_sketch", {})
    server._route_tool("solidworks_create_extrusion", {"depth": 3.0, "reverse": True, "merge": True})

    # Save & Export
    server._route_tool("solidworks_save_document", {"path": str(target)})
    server._route_tool("solidworks_save_document", {"path": str(EXPORTS_DIR / "SmartBottle_Part1_Cradle.STEP")})
    server._route_tool("solidworks_save_document", {"path": str(EXPORTS_DIR / "SmartBottle_Part1_Cradle.STL")})
    server._route_tool("solidworks_capture_views", {
        "views": ["ISOMETRIC", "FRONT", "TOP", "BOTTOM"],
        "outputDir": str(INSPECTION_DIR),
        "prefix": "SmartBottle_Part1_Cradle"
    })
    server._route_tool("solidworks_close_document", {})
    print(f"   [+] Saved {target.name} with real helical thread!")


def build_real_threaded_collar(server):
    target = CAD_MODELS_DIR / "SmartBottle_Part1B_ClampCollar.SLDPRT"
    print("\n" + "="*60)
    print("  BUILDING PART 1B: COLLAR WITH REAL HELICAL INTERNAL THREAD")
    print("="*60)

    server._route_tool("solidworks_new_part", {})
    doc = server.connection.app.ActiveDoc

    # 1. Base Revolve Body (Smooth inner cylinder bore WITHOUT concentric flanges)
    server._route_tool("solidworks_create_sketch", {"plane": "Front"})
    server._route_tool("solidworks_sketch_centerline", {"x1": 0.0, "y1": 0.0, "x2": 0.0, "y2": 25.0})

    profile = [
        (39.5, 0.0),       # P0: Inner bottom bore (R = 39.5 mm, Ø79.0 mm, clears 39.2mm root)
        (43.0, 0.0),       # P1: Outer bottom edge (OD 86 mm)
        (43.0, 18.0),      # P2: Outer top edge
        (39.0, 18.0),      # P3: Top inner lead-in chamfer
        (37.5, 16.0),      # P4: Conical compression throat (narrowest Ø75.0mm)
        (38.5, 9.0),       # P5: Conical ramp base
        (39.5, 9.0),       # P6: Top of cylindrical thread zone
        (39.5, 0.0)        # P0: Close profile
    ]

    for i in range(len(profile) - 1):
        pt1 = profile[i]
        pt2 = profile[i+1]
        server._route_tool("solidworks_sketch_line", {
            "x1": pt1[0], "y1": pt1[1],
            "x2": pt2[0], "y2": pt2[1]
        })

    server._route_tool("solidworks_exit_sketch", {})
    server._route_tool("solidworks_revolve", {"angle": 360.0})
    print("   [+] Smooth collar body revolved.")

    # 2. Real Internal Helical Thread Groove:
    # Sketch circle for helix on bottom face (plane Top) at R = 39.5 mm
    server._route_tool("solidworks_create_sketch", {"plane": "Top"})
    server._route_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 39.5})
    server._route_tool("solidworks_exit_sketch", {})

    doc.ClearSelection2(True)
    sketch_helix = doc.FeatureByName("Sketch2")
    sketch_helix.Select2(False, 0)

    # InsertHelix: Height 8.0mm, Pitch 4.0mm, 2.0 revolutions, startAngle = 0.0 rad
    doc.InsertHelix(
        False,       # Reversed (upwards in +Y)
        True,        # Clockwised
        False,       # Tapered
        False,       # Outward
        2,           # Helixdef (Height and Pitch)
        0.008,       # Height (8mm, from Y=0.0 to Y=8.0)
        0.004,       # Pitch (4mm)
        2.0,         # Revolution (2 full turns)
        0.0,         # TaperAngle
        0.0          # Startangle (0.0 rad, on Right plane at X=39.5, Z=0)
    )

    helix_name = "Helix/Spiral1"
    f = doc.FirstFeature
    while f:
        if "helix" in f.GetTypeName2.lower():
            helix_name = f.Name
            break
        f = f.GetNextFeature
    print(f"   [+] Internal Helix created: {helix_name}")

    # 3. Thread groove cross-section profile on Right plane at (X = 39.5, Y = 0.0):
    server._route_tool("solidworks_create_sketch", {"plane": "Right"})
    # Internal groove cut profile:
    # Mouth at inner wall X = 39.5: from Y = -0.7 to Y = +0.7 mm
    # Root inside collar at X = 40.8: from Y = -0.3 to Y = +0.3 mm (giving 0.4mm clearance for 40.4mm crest)
    server._route_tool("solidworks_sketch_line", {"x1": 39.3, "y1": -0.8, "x2": 40.8, "y2": -0.3})
    server._route_tool("solidworks_sketch_line", {"x1": 40.8, "y1": -0.3, "x2": 40.8, "y2": 0.3})
    server._route_tool("solidworks_sketch_line", {"x1": 40.8, "y1": 0.3, "x2": 39.3, "y2": 0.8})
    server._route_tool("solidworks_sketch_line", {"x1": 39.3, "y1": 0.8, "x2": 39.3, "y2": -0.8})
    server._route_tool("solidworks_exit_sketch", {})

    # Cut sweep along helix
    doc.ClearSelection2(True)
    callout = make_callout()
    doc.Extension.SelectByID2("Sketch3", "SKETCH", 0, 0, 0, False, 1, callout, 0)
    doc.Extension.SelectByID2(helix_name, "REFERENCECURVES", 0, 0, 0, True, 4, callout, 0)

    cut_res = doc.FeatureManager.InsertCutSwept5(
        False, False, 0, False, False, False, True,
        0, 0.0, 0.0, False, 0, 0, False, 0.0, False, True,
        0, 0, 0, 0, 0
    )
    print("   [+] Real Helical Internal Thread Cut:", cut_res.Name if cut_res else "Failed")

    # 4. 12x Ergonomic Grip Flutes along outer perimeter
    server._route_tool("solidworks_look_at_model", {"view": "TOP", "zoomToFit": True})
    server._route_tool("solidworks_create_sketch", {"plane": "Top"})
    for i in range(12):
        angle_deg = i * 30.0
        angle_rad = math.radians(angle_deg)
        cx = 43.0 * math.cos(angle_rad)
        cy = 43.0 * math.sin(angle_rad)
        server._route_tool("solidworks_sketch_circle", {"centerX": cx, "centerY": cy, "radius": 1.0})
    server._route_tool("solidworks_exit_sketch", {})
    server._route_tool("solidworks_create_cut_extrusion", {"depth": 18.0, "endCondition": "THROUGH_ALL"})

    # Save & Export
    server._route_tool("solidworks_save_document", {"path": str(target)})
    server._route_tool("solidworks_save_document", {"path": str(EXPORTS_DIR / "SmartBottle_Part1B_ClampCollar.STEP")})
    server._route_tool("solidworks_save_document", {"path": str(EXPORTS_DIR / "SmartBottle_Part1B_ClampCollar.STL")})
    server._route_tool("solidworks_capture_views", {
        "views": ["ISOMETRIC", "FRONT", "TOP", "BOTTOM"],
        "outputDir": str(INSPECTION_DIR),
        "prefix": "SmartBottle_Part1B_ClampCollar"
    })
    server._route_tool("solidworks_close_document", {})
    print(f"   [+] Saved {target.name} with real internal helical thread!")


def main():
    server = SolidWorksMCPServer()
    if not server.connection.connect():
        print("[!] Connection failed.")
        return

    build_real_threaded_cradle(server)
    build_real_threaded_collar(server)

    try:
        app = server.connection.app
        for _ in range(10):
            d = app.ActiveDoc
            if not d: break
            app.QuitDoc(str(d.GetTitle()))
        app.ExitApp()
    except Exception:
        pass


if __name__ == "__main__":
    main()
