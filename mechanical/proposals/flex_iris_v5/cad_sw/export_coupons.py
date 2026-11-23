r"""
export_coupons.py - tooth test rings cut from the real parts (SolidWorks MCP venv, short working dir).

coupon_crown  = crown  R34..43, Y42.25..44 (groove with teeth)
coupon_cradle = cradle R34..43, Y40..42.75 (face gear, M4 access)
The cuts are made on scratch copies that are never saved as parts; only stl/iris86_coupon_*.STL is written.
Run export_stl.py's settings first time through this script: it sets the same fine STL preferences and restores them.
"""
import os
import shutil
import sys
from pathlib import Path

import win32com.client
from win32com.client import VARIANT
import pythoncom

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from swkit import NOTHING, P, Part, restore_prefs  # noqa: E402
import export_stl as ex  # noqa: E402

COUPONS = {
    "crown": [(0, 40), (34, 40), (34, 44), (50, 44), (50, 90), (0, 90)],
    "cradle": [(0, 15), (60, 15), (60, 40), (34, 40), (34, 60), (0, 60)],
}


def main():
    app = win32com.client.Dispatch("SldWorks.Application")
    saved = (app.GetUserPreferenceIntegerValue(ex.QUALITY), app.GetUserPreferenceDoubleValue(ex.DEVIATION),
             app.GetUserPreferenceDoubleValue(ex.ANGLE), app.GetUserPreferenceIntegerValue(ex.UNITS),
             app.GetUserPreferenceToggle(ex.NO_TRANSLATE))
    try:
        app.SetUserPreferenceToggle(ex.BINARY, True)
        app.SetUserPreferenceToggle(ex.NO_TRANSLATE, True)
        app.SetUserPreferenceIntegerValue(ex.QUALITY, ex.CUSTOM_QUALITY)
        app.SetUserPreferenceIntegerValue(ex.UNITS, ex.UNITS_MM)
        app.SetUserPreferenceDoubleValue(ex.DEVIATION, 1e-5)
        for nm, prof in COUPONS.items():
            tmp = Path(os.environ["TEMP"]) / f"iris86_coupon_{nm}.SLDPRT"
            if tmp.exists():
                tmp.unlink()
            shutil.copy2(HERE / "parts" / f"iris86_{nm}.SLDPRT", tmp)
            os.chmod(tmp, 0o666)
            p = Part(app, f"coupon_{nm}", {}, open_path=tmp)
            p.sketch("Front Plane", "SK_coupon")
            p.centerline((0, prof[0][1]), (0, prof[-1][1]))
            p.poly(prof)
            p.end_sketch(fully=False)
            p.revolve("SK_coupon", "Cut_coupon", angle=360, cut=True)
            r = p.rebuild_check()
            target = HERE / "stl" / f"iris86_coupon_{nm}.STL"
            if target.exists():
                target.unlink()
            e = VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
            w = VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
            ok = p.ext.SaveAs(str(target), 0, 1, NOTHING, e, w)
            print(nm, ok, f"volume {r['volume']:.0f} mm3, bodies {r['bodies']}, bbox {p.bbox()}", flush=True)
            app.CloseDoc(P(p.m, "GetTitle"))
            tmp.unlink()
    finally:
        restore_prefs(app)
        app.SetUserPreferenceIntegerValue(ex.QUALITY, saved[0])
        app.SetUserPreferenceDoubleValue(ex.DEVIATION, saved[1])
        app.SetUserPreferenceDoubleValue(ex.ANGLE, saved[2])
        app.SetUserPreferenceIntegerValue(ex.UNITS, saved[3])
        app.SetUserPreferenceToggle(ex.NO_TRANSLATE, saved[4])


if __name__ == "__main__":
    main()
