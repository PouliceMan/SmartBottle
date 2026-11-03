r"""
inspect_part.py — open a built iris part, list every feature dimension (value, linked or not), the equations, and
optionally run a parametric flex test: change one global, rebuild, report errors/volume, then restore it.
Usage: python inspect_part.py <part name without extension> [global=value ...]
"""
import sys
from pathlib import Path

import pythoncom
import win32com.client
from win32com.client import VARIANT

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from swkit import P, MM, feature_error  # noqa: E402


def body_volume(m):
    return sum(b.GetMassProperties(1.0)[3] * 1e9 for b in (m.GetBodies2(0, True) or []))


def errors(m):
    bad = []
    f = P(m, "FirstFeature")
    while f is not None:
        code = feature_error(f)
        if code:
            bad.append((f.Name, code))
        f = P(f, "GetNextFeature")
    return bad


def main():
    name = sys.argv[1]
    flex = [a.split("=") for a in sys.argv[2:]]
    app = win32com.client.Dispatch("SldWorks.Application")
    err = VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    wrn = VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    m = app.OpenDoc6(str(HERE / "parts" / f"{name}.SLDPRT"), 1, 1, "", err, wrn)
    eq = P(m, "GetEquationMgr")
    eqs = [eq.Equation(i) for i in range(P(eq, "GetCount"))]
    driven = {e.split("=")[0].strip().strip('"') for e in eqs}
    f = P(m, "FirstFeature")
    total = linked = 0
    listed = set()
    while f is not None:
        d = P(f, "GetFirstDisplayDimension")
        while d is not None:
            dim = P(d, "GetDimension2", 0)
            full = P(dim, "FullName")
            short = full.split("@")[0] + "@" + full.split("@")[1]
            val = P(dim, "SystemValue")
            typ = P(d, "Type2")
            shown = f"{val*57.2958:.3f} deg" if typ == 3 else f"{val/MM:.3f} mm"
            is_l = short in driven
            if short in listed:
                d = f.GetNextDisplayDimension(d)
                continue
            listed.add(short)
            total += 1
            linked += is_l
            print(f"  {short:32s} {shown:>14s}  {'linked' if is_l else 'NUMERIC'}")
            d = f.GetNextDisplayDimension(d)
        f = P(f, "GetNextFeature")
    print(f"{name}: {linked}/{total} dimensions driven by global variables; {len(eqs)} equations")
    v0 = body_volume(m)
    print(f"volume {v0:.1f} mm^3, errors {errors(m) or 'none'}")
    for k, v in flex:
        idx = next(i for i, e in enumerate(eqs) if e.startswith(f'"{k}"'))
        old = eqs[idx]
        eq.Equation(idx, f'"{k}" = {v}')
        m.ForceRebuild3(False)
        print(f"flex {k} -> {v}: volume {body_volume(m):.1f} mm^3, errors {errors(m) or 'none'}")
        eq.Equation(idx, old)
        m.ForceRebuild3(False)
        print(f"restored {old}: volume {body_volume(m):.1f} mm^3")
    app.CloseDoc(P(m, "GetTitle"))


if __name__ == "__main__":
    main()
