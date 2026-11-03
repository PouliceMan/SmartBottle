import sys, pythoncom, win32com.client
from pathlib import Path
from win32com.client import VARIANT
D = Path(sys.argv[1]); sys.path.insert(0, str(D)); from swkit import P, NOTHING
out = D / "renders"; out.mkdir(exist_ok=True)
app = win32com.client.Dispatch("SldWorks.Application")
app.CloseAllDocuments(True)
jobs = [("iris86_open.SLDASM", 2, [("*Isometric", "open_iso"), ("*Top", "open_top")]),
        ("iris86_closed.SLDASM", 2, [("*Isometric", "closed_iso"), ("*Top", "closed_top")]),
        ("parts/iris86_crown.SLDPRT", 1, [("*Isometric", "crown_iso"), ("*Bottom", "crown_bottom")]),
        ("parts/iris86_stick.SLDPRT", 1, [("*Isometric", "stick_iso")]),
        ("parts/iris86_bridge.SLDPRT", 1, [("*Isometric", "bridge_iso")]),
        ("parts/iris86_plate.SLDPRT", 1, [("*Isometric", "plate_iso")])]
for f, typ, views in jobs:
    e = VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0); w = VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    m = app.OpenDoc6(str(D / f), typ, 1, "", e, w)
    app.ActivateDoc3(P(m, "GetTitle"), False, 0, e)
    f0 = P(m, "FirstFeature")                     # hide reference planes and axes in the pictures (doc not saved)
    while f0 is not None:
        if P(f0, "GetTypeName2") in ("RefPlane", "RefAxis"):
            m.ClearSelection2(True)
            f0.Select2(False, 0)
            P(m, "BlankRefGeom")
        f0 = P(f0, "GetNextFeature")
    m.ClearSelection2(True)
    for view, name in views:
        m.ShowNamedView2(view, -1)
        P(m, "ViewZoomtofit2")
        tgt = out / f"{name}.png"
        if tgt.exists(): tgt.unlink()
        ok = m.Extension.SaveAs(str(tgt), 0, 1, NOTHING, e, w)
        print(name, ok)
    app.CloseDoc(P(m, "GetTitle"))
