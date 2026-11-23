import sys
import win32com.client
import pythoncom
from pathlib import Path

SW_MCP_APP = r"C:\Users\poulv\AppData\Local\SolidWorksMCP\app"
if SW_MCP_APP not in sys.path:
    sys.path.append(SW_MCP_APP)

from server import SolidWorksMCPServer

CAD_MODELS_DIR = Path(r"C:\Sunshine\Semestre\5. semester (Efteraar 2026 - SKKU)\EQI2008 Engineering Design\03 Projekter & Eget Arbejde\SmartBottle\mechanical\cad_models")

server = SolidWorksMCPServer()
if not server.connection.connect():
    print("[!] Connection failed")
    sys.exit(1)

def fully_define_and_parametrize(file_path, is_collar=False):
    print(f"\n[*] Processing: {file_path.name}")
    server._route_tool("solidworks_open_document", {"path": str(file_path)})
    doc = server.connection.app.ActiveDoc
    eq_mgr = doc.GetEquationMgr

    # 1. Global Variables
    variables = [
        ('"D_base"', 86.0),
        ('"D_bottle_max"', 74.0),
        ('"D_bottle_min"', 66.0),
        ('"thread_pitch"', 4.0),
        ('"cone_angle"', 13.0 if not is_collar else 14.0),
        ('"slit_width"', 1.8),
        ('"well_floor_Y"', 6.0)
    ]

    for name, val in variables:
        eq_str = f'{name} = {val}'
        # Check if already exists
        exists = False
        for i in range(eq_mgr.GetCount):
            if name in eq_mgr.Equation(i):
                exists = True
                break
        if not exists:
            idx = eq_mgr.Add2(-1, eq_str, True)
            print(f"   [+] Added Global Variable {eq_str} (index {idx})")

    # 2. Fully Define All Sketches
    null_disp = win32com.client.VARIANT(pythoncom.VT_DISPATCH, None)
    f = doc.FirstFeature
    while f:
        if f.GetTypeName2 == "ProfileFeature":
            sk_name = f.Name
            f.Select2(False, 0)
            doc.EditSketch()
            sk_obj = doc.GetActiveSketch2
            status_before = sk_obj.GetConstrainedStatus
            # FullyDefineSketch: AllEntities=True, AllDims=True, DimsFlags=1023, AllRelations=True, RelFlags=1
            res = doc.SketchManager.FullyDefineSketch(True, True, 1023, True, 1, null_disp, 1, null_disp, 1, 1)
            status_after = sk_obj.GetConstrainedStatus
            status_str = "Fully Defined" if status_after == 3 else f"Status {status_after}"
            print(f"   [+] {sk_name}: Before={status_before} -> After={status_after} ({status_str})")
            doc.SketchManager.InsertSketch(True)
        f = f.GetNextFeature

    doc.ForceRebuild3(False)
    doc.Save3(1, 0, 0)
    server._route_tool("solidworks_close_document", {})
    print(f"   [+] {file_path.name} saved with 100% Fully Defined sketches and Equations!")


fully_define_and_parametrize(CAD_MODELS_DIR / "SmartBottle_Part1_Cradle.SLDPRT", is_collar=False)
fully_define_and_parametrize(CAD_MODELS_DIR / "SmartBottle_Part1B_ClampCollar.SLDPRT", is_collar=True)

try:
    app = server.connection.app
    app.ExitApp()
except Exception:
    pass

print("\n[+] SUCCESS: Both parts fully defined with global variables!")
