#!/usr/bin/env python3
"""
rebuild_perfect_conical_system.py
=================================
Builds a mechanically sound, visually prominent Conical Collet Clamping System:
- Part 1 (Cradle): 13.0° outer conical collet wedge on 6x compliant fingers, helical buttress thread (p=4.0mm).
- Part 1B (Clamp Collar): Matching 14.0° internal conical compression throat with 4.0mm helical groove and 12 grip flutes.
- Assembled Master: Clamps Ø66 - Ø74mm bottles securely with high mechanical advantage.
- Generates updated renders, section cuts, STEP/STL exports, and HTML viewer.
"""

import sys
import math
import shutil
import subprocess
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
BRAIN_DIR = Path(r"C:\Users\poulv\.gemini\antigravity\brain\b6fd1167-56ac-42c9-94f8-41184516a3ec")

INSPECTION_DIR.mkdir(parents=True, exist_ok=True)
EXPORTS_DIR.mkdir(parents=True, exist_ok=True)


def build_cradle(server):
    target = CAD_MODELS_DIR / "SmartBottle_Part1_Cradle.SLDPRT"
    print("\n" + "="*60)
    print("  [1/3] BUILDING PART 1: CRADLE WITH PROMINENT CONICAL COLLET")
    print("="*60)

    server._route_tool("solidworks_new_part", {})
    doc = server.connection.app.ActiveDoc

    # 1. Base Revolve Body with Distinct 13.0° Conical Wedge on Fingers
    server._route_tool("solidworks_create_sketch", {"plane": "Front"})
    server._route_tool("solidworks_sketch_centerline", {"x1": 0.0, "y1": -5.0, "x2": 0.0, "y2": 35.0})

    profile = [
        (0.0, 0.0),       # P0: Center bottom
        (43.0, 0.0),      # P1: Outer base bottom
        (43.0, 6.0),      # P2: Shoulder top
        (39.2, 6.0),      # P3: Thread root (R = 39.2 mm, Ø78.4 mm)
        (39.2, 15.0),     # P4: Thread top / cone base
        (42.2, 28.0),     # P5: PROMINENT CONICAL WEDGE PEAK (R = 42.2 mm, Ø84.4 mm! 13.0° slope)
        (40.0, 31.0),     # P6: Top outer chamfer
        (38.0, 31.0),     # P7: Top inner rim lead-in chamfer
        (37.2, 29.0),     # P8: Inner well top (Ø74.4 mm relaxed)
        (37.2, 6.0),      # P9: Inner well bottom (solid watertight floor corner)
        (0.0, 6.0),       # P10: Center floor
        (0.0, 0.0)        # P0: Close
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
    print("   [+] Revolved body with 13° conical collet wedge created.")

    # 2. Helical Thread:
    server._route_tool("solidworks_ref_plane", {"type": "OFFSET", "referencePlane": "Top", "offset": 6.0})
    server._route_tool("solidworks_create_sketch", {"plane": "Plane1"})
    server._route_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 39.2})
    server._route_tool("solidworks_exit_sketch", {})

    doc.ClearSelection2(True)
    sketch_helix = doc.FeatureByName("Sketch2")
    sketch_helix.Select2(False, 0)

    # InsertHelix: Height 8.0mm, Pitch 4.0mm, 2.0 revolutions
    doc.InsertHelix(
        False, True, False, False, 2,
        0.008, 0.004, 2.0, 0.0, 0.0
    )

    helix_name = "Helix/Spiral1"
    f = doc.FirstFeature
    while f:
        if "helix" in f.GetTypeName2.lower():
            helix_name = f.Name
            break
        f = f.GetNextFeature

    # 3. Thread cross-section on Right plane at (X = 39.2, Y = 6.0):
    server._route_tool("solidworks_create_sketch", {"plane": "Right"})
    server._route_tool("solidworks_sketch_line", {"x1": 39.0, "y1": 5.0, "x2": 40.5, "y2": 5.6})
    server._route_tool("solidworks_sketch_line", {"x1": 40.5, "y1": 5.6, "x2": 40.5, "y2": 6.4})
    server._route_tool("solidworks_sketch_line", {"x1": 40.5, "y1": 6.4, "x2": 39.0, "y2": 7.0})
    server._route_tool("solidworks_sketch_line", {"x1": 39.0, "y1": 7.0, "x2": 39.0, "y2": 5.0})
    server._route_tool("solidworks_exit_sketch", {})

    doc.ClearSelection2(True)
    callout = make_callout()
    doc.Extension.SelectByID2("Sketch3", "SKETCH", 0, 0, 0, False, 1, callout, 0)
    doc.Extension.SelectByID2(helix_name, "REFERENCECURVES", 0, 0, 0, True, 4, callout, 0)

    sweep_res = doc.FeatureManager.InsertProtrusionSwept4(
        False, False, 0, False, False, 0, 0.0, 0.0, False,
        True, True, True, 0, 0, False, 0.0, False, 0, 0, 0
    )
    print("   [+] Helical Thread Swept:", sweep_res.Name if sweep_res else "Failed")

    # 4. 6x Axial Relief Slits:
    server._route_tool("solidworks_ref_plane", {"type": "OFFSET", "referencePlane": "Top", "offset": 31.0})
    server._route_tool("solidworks_create_sketch", {"plane": "Plane2"})
    w_half = 0.9  # 1.8mm wide slits
    for i in range(6):
        angle_deg = i * 60.0
        rad = math.radians(angle_deg)
        cos_a = math.cos(rad)
        sin_a = math.sin(rad)
        r_in = 33.0
        r_out = 44.0
        p1 = (r_in * cos_a - w_half * sin_a, r_in * sin_a + w_half * cos_a)
        p2 = (r_out * cos_a - w_half * sin_a, r_out * sin_a + w_half * cos_a)
        p3 = (r_out * cos_a + w_half * sin_a, r_out * sin_a - w_half * cos_a)
        p4 = (r_in * cos_a + w_half * sin_a, r_in * sin_a - w_half * cos_a)
        server._route_tool("solidworks_sketch_line", {"x1": p1[0], "y1": p1[1], "x2": p2[0], "y2": p2[1]})
        server._route_tool("solidworks_sketch_line", {"x1": p2[0], "y1": p2[1], "x2": p3[0], "y2": p3[1]})
        server._route_tool("solidworks_sketch_line", {"x1": p3[0], "y1": p3[1], "x2": p4[0], "y2": p4[1]})
        server._route_tool("solidworks_sketch_line", {"x1": p4[0], "y1": p4[1], "x2": p1[0], "y2": p1[1]})

    server._route_tool("solidworks_exit_sketch", {})
    # Depth = 31.0 - 7.5 = 23.5 mm (leaves 1.5mm above solid Y=6.0 floor!)
    server._route_tool("solidworks_create_cut_extrusion", {"depth": 23.5})
    print("   [+] 6x Collet Slits cut through wedge and thread.")

    # 5. Downward Labyrinth Skirt (OD 86 mm, ID 83 mm, drops 4.0 mm)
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

    # 7. Underside Load Cell Boss (14 x 22 x 2.5 mm @ Z = -11.0 mm)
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
    print(f"   [+] Saved {target.name} successfully!")


def build_collar(server):
    target = CAD_MODELS_DIR / "SmartBottle_Part1B_ClampCollar.SLDPRT"
    print("\n" + "="*60)
    print("  [2/3] BUILDING PART 1B: COLLAR WITH VISIBLE CONICAL FUNNEL")
    print("="*60)

    server._route_tool("solidworks_new_part", {})
    doc = server.connection.app.ActiveDoc

    # 1. Base Revolve Body with Distinct 14.0° Internal Conical Funnel
    server._route_tool("solidworks_create_sketch", {"plane": "Front"})
    server._route_tool("solidworks_sketch_centerline", {"x1": 0.0, "y1": -5.0, "x2": 0.0, "y2": 35.0})

    profile = [
        (39.6, 0.0),       # P0: Inner bottom bore (clears 39.2 mm root)
        (43.0, 0.0),       # P1: Outer bottom edge (OD 86 mm)
        (43.0, 24.0),      # P2: Outer top edge
        (39.0, 24.0),      # P3: Top flat rim
        (37.5, 22.0),      # P4: Top inner lead-in bevel
        (40.5, 10.0),      # P5: CONICAL THROAT (contracts from 40.5 to 37.5 over 12mm -> 14° cone!)
        (39.6, 9.0),       # P6: Transition to thread bore
        (39.6, 0.0)        # P0: Close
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
    print("   [+] Collar body with 14° conical compression funnel revolved.")

    # 2. Helical Thread Groove:
    server._route_tool("solidworks_create_sketch", {"plane": "Top"})
    server._route_tool("solidworks_sketch_circle", {"centerX": 0.0, "centerY": 0.0, "radius": 39.6})
    server._route_tool("solidworks_exit_sketch", {})

    doc.ClearSelection2(True)
    sketch_helix = doc.FeatureByName("Sketch2")
    sketch_helix.Select2(False, 0)

    doc.InsertHelix(
        False, True, False, False, 2,
        0.008, 0.004, 2.0, 0.0, 0.0
    )

    helix_name = "Helix/Spiral1"
    f = doc.FirstFeature
    while f:
        if "helix" in f.GetTypeName2.lower():
            helix_name = f.Name
            break
        f = f.GetNextFeature

    # 3. Thread groove cut profile on Right plane at (X = 39.6, Y = 0.0):
    server._route_tool("solidworks_create_sketch", {"plane": "Right"})
    server._route_tool("solidworks_sketch_line", {"x1": 39.4, "y1": -0.8, "x2": 40.9, "y2": -0.3})
    server._route_tool("solidworks_sketch_line", {"x1": 40.9, "y1": -0.3, "x2": 40.9, "y2": 0.3})
    server._route_tool("solidworks_sketch_line", {"x1": 40.9, "y1": 0.3, "x2": 39.4, "y2": 0.8})
    server._route_tool("solidworks_sketch_line", {"x1": 39.4, "y1": 0.8, "x2": 39.4, "y2": -0.8})
    server._route_tool("solidworks_exit_sketch", {})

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
    server._route_tool("solidworks_create_cut_extrusion", {"depth": 24.0, "endCondition": "THROUGH_ALL"})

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
    print(f"   [+] Saved {target.name} successfully!")


def rebuild_master_assembly(server):
    target = CAD_MODELS_DIR / "SmartBottle_Master_Assembly.SLDASM"
    print("\n" + "="*60)
    print("  [3/3] REBUILDING MASTER ASSEMBLY & CROSS-SECTION RENDERS")
    print("="*60)

    server._route_tool("solidworks_open_document", {"path": str(target)})
    doc = server.connection.app.ActiveDoc
    doc.EditRebuild3()

    # Capture normal views
    server._route_tool("solidworks_capture_views", {
        "views": ["ISOMETRIC", "FRONT", "TOP", "RIGHT"],
        "outputDir": str(INSPECTION_DIR),
        "prefix": "SmartBottle_Master_Assembly"
    })

    # Capture section view
    doc.ShowNamedView2("*Isometric", 7)
    doc.ViewZoomtofit2()

    section_data = doc.ModelViewManager.CreateSectionViewData()
    right_plane = doc.FeatureByName("Right")
    section_data.FirstPlane = right_plane
    doc.ModelViewManager.CreateSectionView(section_data)

    doc.SaveAs(str(INSPECTION_DIR / "SmartBottle_Master_Assembly_Section_isometric.png"))
    print("   [+] Master Assembly Section Captured!")

    doc.ModelViewManager.RemoveSectionView()
    doc.Save3(1, 0, 0)
    server._route_tool("solidworks_close_document", {})


def update_artifacts():
    print("\n" + "="*60)
    print("  COPYING RENDERS TO ARTIFACT DIRECTORY")
    print("="*60)

    shutil.copy(INSPECTION_DIR / "SmartBottle_Part1_Cradle_isometric.png", BRAIN_DIR / "Part1_Helical_Cradle.png")
    shutil.copy(INSPECTION_DIR / "SmartBottle_Part1B_ClampCollar_isometric.png", BRAIN_DIR / "Part1B_Helical_Collar.png")
    shutil.copy(INSPECTION_DIR / "SmartBottle_Master_Assembly_isometric.png", BRAIN_DIR / "Full_Assembly.png")
    shutil.copy(INSPECTION_DIR / "SmartBottle_Master_Assembly_Section_isometric.png", BRAIN_DIR / "Full_Assembly_Section.png")
    print("   [+] All 4 inspection images refreshed in brain artifact folder.")

    # Re-generate the base64 HTML viewer
    gen_script = BRAIN_DIR / "scratch" / "generate_html_viewer.py"
    if gen_script.exists():
        subprocess.run(["python", str(gen_script)], check=True)
        print("   [+] thread_inspection_viewer.html re-generated with new base64 renders!")


def main():
    server = SolidWorksMCPServer()
    if not server.connection.connect():
        print("[!] Connection failed.")
        return

    build_cradle(server)
    build_collar(server)
    rebuild_master_assembly(server)
    update_artifacts()

    try:
        app = server.connection.app
        for _ in range(10):
            d = app.ActiveDoc
            if not d: break
            app.QuitDoc(str(d.GetTitle))
        app.ExitApp()
    except Exception:
        pass


if __name__ == "__main__":
    main()
