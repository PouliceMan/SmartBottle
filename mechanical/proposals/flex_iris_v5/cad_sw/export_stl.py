r"""
export_stl.py - fine STL export of the iris parts for slicing (SolidWorks MCP venv, short working dir).

Writes stl/iris86_<part>.STL in assembly coordinates (mm, binary), chord deviation 0.01 mm, angle 5 deg.
The STL preferences are saved and restored. Constants read from swconst.tlb.
Usage: cd %TEMP% && <venv python> <this file> [part ...]     (no args = all parts)
"""
import math
import sys
from pathlib import Path

import pythoncom
import win32com.client
from win32com.client import VARIANT

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from swkit import NOTHING, P  # noqa: E402

ALL = ["stick", "bridge", "pin", "plate", "crown", "cradle"]
BINARY, NO_TRANSLATE = 69, 71                      # swSTLBinaryFormat, swSTLDontTranslateToPositive
QUALITY, UNITS = 78, 211                           # swSTLQuality, swExportStlUnits
DEVIATION, ANGLE = 2, 3                            # swSTLDeviation (m), swSTLAngleTolerance (rad)
CUSTOM_QUALITY, UNITS_MM = 2, 0                    # swSTLQuality_e custom, swLengthUnit_e mm


def main():
    app = win32com.client.Dispatch("SldWorks.Application")
    out = HERE / "stl"
    out.mkdir(exist_ok=True)
    saved = dict(tog={k: app.GetUserPreferenceToggle(k) for k in (BINARY, NO_TRANSLATE)},
                 num={k: app.GetUserPreferenceIntegerValue(k) for k in (QUALITY, UNITS)},
                 dbl={k: app.GetUserPreferenceDoubleValue(k) for k in (DEVIATION, ANGLE)})
    try:
        app.SetUserPreferenceToggle(BINARY, True)
        app.SetUserPreferenceToggle(NO_TRANSLATE, True)
        app.SetUserPreferenceIntegerValue(QUALITY, CUSTOM_QUALITY)
        app.SetUserPreferenceIntegerValue(UNITS, UNITS_MM)
        app.SetUserPreferenceDoubleValue(DEVIATION, 1e-5)
        app.SetUserPreferenceDoubleValue(ANGLE, math.radians(5.0))
        for nm in sys.argv[1:] or ALL:
            src = HERE / "parts" / f"iris86_{nm}.SLDPRT"
            e = VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
            w = VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
            m = app.OpenDoc6(str(src), 1, 1 | 2, "", e, w)      # silent, read-only
            if m is None:
                raise RuntimeError(f"open {src} failed: {e.value}")
            target = out / f"iris86_{nm}.STL"
            if target.exists():
                target.unlink()                                 # own generated output
            e = VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
            w = VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
            ok = m.Extension.SaveAs(str(target), 0, 1, NOTHING, e, w)
            print(f"{nm}: {ok} {target.stat().st_size / 1e6:.2f} MB", flush=True)
            app.CloseDoc(P(m, "GetTitle"))
    finally:
        for k, v in saved["tog"].items():
            app.SetUserPreferenceToggle(k, v)
        for k, v in saved["num"].items():
            app.SetUserPreferenceIntegerValue(k, v)
        for k, v in saved["dbl"].items():
            app.SetUserPreferenceDoubleValue(k, v)


if __name__ == "__main__":
    main()
