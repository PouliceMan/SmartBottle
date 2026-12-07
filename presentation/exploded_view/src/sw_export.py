"""Export every component of the SmartBottle v4.4 assembly to STL + its assembly transform (JSON).

Run with the SolidWorksMCP venv python from a short cwd.
Each part is exported in its own coordinates; the part bounding box (GetPartBox) is saved too, so the
mesh can be shifted back if SolidWorks moved it into positive space on export.
"""
import json
import os
import sys

import pythoncom
import win32com.client
from win32com.client import VARIANT

ASM = sys.argv[1]
OUT = sys.argv[2]
os.makedirs(OUT, exist_ok=True)


import types


def P(obj, name):
    """win32com exposes 0-arg members either as properties or bound methods (COM objects are callable too)."""
    v = getattr(obj, name)
    return v() if isinstance(v, types.MethodType) else v


sw = win32com.client.Dispatch("SldWorks.Application")
sw.Visible = True
err = VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
wrn = VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
asm = sw.OpenDoc6(ASM, 2, 1, "", err, wrn)
if asm is None:
    sys.exit(f"could not open assembly, err={err.value}")
asm_title = P(asm, "GetTitle")
comps = asm.GetComponents(True)
info = []
done = {}
for c in comps:
    name = P(c, "Name2")
    path = P(c, "GetPathName")
    supp = P(c, "IsSuppressed")
    hidden = False
    try:
        hidden = c.IsHidden(True)
    except Exception:
        pass
    tr = P(c, "Transform2")
    arr = list(P(tr, "ArrayData")) if tr is not None else None
    info.append({"name": name, "path": path, "suppressed": bool(supp), "hidden": bool(hidden), "xform": arr})
    print("COMP", name, path, "supp" if supp else "", "hidden" if hidden else "")

for c in info:
    path = c["path"]
    if path in done or not path.lower().endswith(".sldprt"):
        c["stl"] = done.get(path)
        continue
    stem = os.path.splitext(os.path.basename(path))[0]
    stl = os.path.join(OUT, stem + ".stl")
    e2 = VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    w2 = VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    doc = sw.OpenDoc6(path, 1, 1, "", e2, w2)
    if doc is None:
        print("FAILED open", path, e2.value)
        continue
    box = list(doc.GetPartBox(True))
    ok = doc.SaveAs3(stl, 0, 2)
    print("STL", stem, "saveas", ok, "box(m)", [round(b * 1000, 2) for b in box])
    done[path] = stl
    c["stl"] = stl
    c["box_m"] = box
    t = P(doc, "GetTitle")
    if t != asm_title:
        sw.CloseDoc(t)

for c in info:
    if c.get("stl") and "box_m" not in c:
        for o in info:
            if o["path"] == c["path"] and "box_m" in o:
                c["box_m"] = o["box_m"]
json.dump(info, open(os.path.join(OUT, "components.json"), "w"), indent=1)
print("WROTE", len(info), "components")
