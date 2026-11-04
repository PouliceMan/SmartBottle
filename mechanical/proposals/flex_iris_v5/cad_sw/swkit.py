r"""
swkit.py — thin SolidWorks API layer for the parametric iris build (SolidWorks 2025, late-bound COM via pywin32).

Conventions (probed live, see ~/.claude memory "smartbottle-cad-v3-handoff"):
  * model Y is vertical. Top-type sketch (x, y) -> model (X, -Z); we call sketch (x, y) the PLAN coordinates.
  * Front-type sketch (x, y) -> model (X, Y).   Right-type sketch (x, y) -> model (-Z, Y).
  * all API lengths are metres; this module takes mm and degrees.
  * 0-arg COM members may bind as properties -> always go through P().
  * offset reference planes only with positive offsets (reverse=True silently lands at 0).
Every sketch is finished with FullyDefineSketch (origin datum, baseline dimensions; GetConstrainedStatus 3 = fully
defined, 2 = under defined); afterwards the sketch's
dimensions are linked to global variables by matching their values against a table of expressions (link()).
"""
import math
import types

import pythoncom
import win32com.client
from win32com.client import VARIANT

MM = 1e-3
NOTHING = VARIANT(pythoncom.VT_DISPATCH, None)


def P(obj, name, *a):
    v = getattr(obj, name)
    return v(*a) if isinstance(v, types.MethodType) else v


def feature_error(f):
    """rebuild error code of a feature (0 = ok); GetErrorCode2 needs a by-ref IsWarning argument"""
    warn = VARIANT(pythoncom.VT_BYREF | pythoncom.VT_BOOL, False)
    code = f.GetErrorCode2(warn)
    code = code[0] if isinstance(code, tuple) else code
    return 0 if warn.value else code


# user preferences switched off while the script sketches (restored by restore_prefs()):
# 10 input-dimension-value box (modal, blocks COM), 249/95 sketch inference, 60/61 snap to points/angle, 266-280 sketch
# snaps. With these on, solver entry pulls 0.5 mm offsets onto neighbouring points (probed: stick volume 3358 -> 4105).
SCRIPT_PREFS = [10, 249, 95, 60, 61] + list(range(266, 281))
_saved_prefs = {}


def script_prefs(app):
    for k in SCRIPT_PREFS:
        if k not in _saved_prefs:
            _saved_prefs[k] = app.GetUserPreferenceToggle(k)
        app.SetUserPreferenceToggle(k, False)


def restore_prefs(app):
    for k, v in _saved_prefs.items():
        app.SetUserPreferenceToggle(k, v)
    _saved_prefs.clear()


class Part:
    def __init__(self, app, name, globals_, open_path=None):
        """open_path: continue an existing part (a scratch copy; save() writes it to the target folder under name)"""
        self.app, self.name = app, name
        script_prefs(app)
        if open_path:
            e = VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
            w = VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
            self.m = app.OpenDoc6(str(open_path), 1, 1, "", e, w)   # silent
            if self.m is None:
                raise RuntimeError(f"open {open_path} failed: {e.value}")
        else:
            tmpl = app.GetUserPreferenceStringValue(8)         # swDefaultTemplatePart
            app.NewDocument(tmpl, 0, 0, 0)
            self.m = app.ActiveDoc
        self.ext, self.sm, self.fm = self.m.Extension, self.m.SketchManager, self.m.FeatureManager
        self.eq = P(self.m, "GetEquationMgr")
        self.g = dict(globals_)
        for k, v in self.g.items():
            unit = "" if k.startswith("n_") else ("deg" if k.startswith("a_") else "mm")
            self.eq.Add2(-1, f'"{k}" = {v:.6g}{unit}', True)
        self.log = []
        self.links = 0
        self.unlinked = []
        self.axis_y = None

    # ------------------------------------------------------------------ selection / planes
    def sel(self, name, typ, append=False, mark=0):
        ok = self.ext.SelectByID2(name, typ, 0, 0, 0, append, mark, NOTHING, 0)
        if not ok:
            raise RuntimeError(f"select {typ} '{name}' failed")

    def last_feature(self):
        f = P(self.m, "FirstFeature")
        last = None
        while f is not None:
            last = f
            f = P(f, "GetNextFeature")
        return last

    def plane_y(self, y, label):
        """Reference plane parallel to Top at model height y (mm, > 0)."""
        self.m.ClearSelection2(True)
        self.sel("Top Plane", "PLANE")
        f = self.fm.InsertRefPlane(8, y * MM, 0, 0, 0, 0)       # 8 = distance
        if f is None:
            raise RuntimeError(f"plane at {y} failed")
        f.Name = label
        self.link_dim(f"D1@{label}", y)
        return label

    def plane_x(self, x, label):
        self.m.ClearSelection2(True)
        self.sel("Right Plane", "PLANE")
        f = self.fm.InsertRefPlane(8, x * MM, 0, 0, 0, 0)
        if f is None:
            raise RuntimeError(f"plane at x {x} failed")
        f.Name = label
        self.link_dim(f"D1@{label}", x)
        return label

    def y_axis(self):
        if self.axis_y:
            return self.axis_y
        self.m.ClearSelection2(True)
        self.sel("Front Plane", "PLANE")
        self.sel("Right Plane", "PLANE", append=True)
        self.m.InsertAxis2(True)
        f = self.last_feature()
        f.Name = "Axis_Y"
        self.axis_y = "Axis_Y"
        return self.axis_y

    # ------------------------------------------------------------------ sketching (mm, plan coordinates)
    def sketch(self, plane, label, plane_y=0.0):
        """plane_y: model height of a plane parallel to Top (needed to pick sketch points by model coordinates)"""
        self._sk_y = plane_y
        self.m.ClearSelection2(True)
        self.sel(plane, "PLANE")
        self.sm.InsertSketch(True)
        # normal entry through the sketch solver: with AddToDB = True, FullyDefineSketch silently does nothing (probed)
        self.sm.AddToDB = False
        self._sk_label = label

    def line(self, p, q, construction=False):
        s = self.sm.CreateLine(p[0] * MM, p[1] * MM, 0, q[0] * MM, q[1] * MM, 0)
        if s is None:
            raise RuntimeError(f"line {p}->{q} failed")
        if construction:
            s.ConstructionGeometry = True
        return s

    def centerline(self, p, q):
        return self.sm.CreateCenterLine(p[0] * MM, p[1] * MM, 0, q[0] * MM, q[1] * MM, 0)

    def arc(self, c, r, a0, a1, construction=False):
        """centre c, radius r, from angle a0 to a1 (deg, CCW)."""
        p = (c[0] + r * math.cos(math.radians(a0)), c[1] + r * math.sin(math.radians(a0)))
        q = (c[0] + r * math.cos(math.radians(a1)), c[1] + r * math.sin(math.radians(a1)))
        s = self.sm.CreateArc(c[0] * MM, c[1] * MM, 0, p[0] * MM, p[1] * MM, 0, q[0] * MM, q[1] * MM, 0, 1)
        if s is None:
            raise RuntimeError(f"arc c{c} r{r} {a0}->{a1} failed")
        if construction:
            s.ConstructionGeometry = True
        self.last_seg = s
        return p, q

    def circle(self, c, r):
        s = self.sm.CreateCircleByRadius(c[0] * MM, c[1] * MM, 0, r * MM)
        if s is None:
            raise RuntimeError("circle failed")

    def poly(self, pts):
        for a, b in zip(pts, pts[1:] + pts[:1]):
            self.line(a, b)

    def rect(self, x0, y0, x1, y1):
        self.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])

    def rect_c(self, c, w, h):
        """centre rectangle: FullyDefineSketch dimensions its centre point from the origin (a corner rectangle only
        gets width and height and its position is left to an implicit relation)"""
        r = self.sm.CreateCenterRectangle(c[0] * MM, c[1] * MM, 0, (c[0] + w / 2) * MM, (c[1] + h / 2) * MM, 0)
        if r is None:
            raise RuntimeError(f"centre rectangle at {c} failed")

    def dim_xy(self, pt, xexpr, yexpr):
        """explicit horizontal + vertical dimension from the origin to sketch point pt (plan mm), linked to expressions.
        FullyDefineSketch does not reliably dimension a free rectangle's position from the origin, so do it here."""
        X, Y, Z = pt[0] * MM, self._sk_y * MM, -pt[1] * MM
        out = []
        for expr, add in ((xexpr, self.m.AddHorizontalDimension2), (yexpr, self.m.AddVerticalDimension2)):
            if expr is None:                      # point on that sketch axis: horizontal/vertical relation to the origin
                self.m.ClearSelection2(True)
                self.ext.SelectByID2("", "SKETCHPOINT", X, Y, Z, False, 0, NOTHING, 0)
                self.ext.SelectByID2("Point1@Origin", "EXTSKETCHPOINT", 0, 0, 0, True, 0, NOTHING, 0)
                self.m.SketchAddConstraints("sgHORIZONTALPOINTS2D" if add == self.m.AddVerticalDimension2
                                            else "sgVERTICALPOINTS2D")
                continue
            self.m.ClearSelection2(True)
            if not self.ext.SelectByID2("", "SKETCHPOINT", X, Y, Z, False, 0, NOTHING, 0):
                raise RuntimeError(f"no sketch point at {pt}")
            if not self.ext.SelectByID2("Point1@Origin", "EXTSKETCHPOINT", 0, 0, 0, True, 0, NOTHING, 0):
                raise RuntimeError("origin not selectable")
            d = add(X + 0.003, Y, Z - 0.003)
            if d is None:
                raise RuntimeError(f"dimension to {pt} failed")
            out.append((P(P(d, "GetDimension2", 0), "FullName"), expr))
        self.m.ClearSelection2(True)
        self._pending = getattr(self, "_pending", []) + out

    def ring_band(self, c, r0, r1, a0, a1):
        """closed region between two arcs about c, closed by radial lines"""
        p0, q0 = self.arc(c, r0, a0, a1)
        p1, q1 = self.arc(c, r1, a0, a1)
        self.line(p0, p1)
        self.line(q0, q1)

    def hexagon(self, af):
        r = af / math.sqrt(3)
        self.poly([(r * math.cos(math.radians(30 + 60 * i)), r * math.sin(math.radians(30 + 60 * i))) for i in range(6)])

    def equation_spline(self, xexpr, yexpr, t0, t1):
        s = self.sm.CreateEquationSpline2(xexpr, yexpr, "", f"{t0}", f"{t1}", False, 0, 0, 0, True, True)
        if s is None:
            raise RuntimeError("equation spline failed")
        return s

    def offset_slot(self, seg, half_width):
        """offset an open curve both ways with arc caps -> closed slot; the curve itself becomes construction"""
        self.m.ClearSelection2(True)
        seg.Select4(False, NOTHING)
        ok = self.sm.SketchOffset2(half_width * MM, True, True, 1, 1, True)
        if not ok:
            raise RuntimeError("sketch offset failed")

    def select_all_sketch_segments(self):
        sk = P(self.sm, "ActiveSketch")
        segs = sk.GetSketchSegments() or []
        self.m.ClearSelection2(True)
        for s in segs:
            s.Select4(True, NOTHING)

    def merge_coincident_points(self):
        """with snapping off, segment ends drawn at the same coordinates stay separate points: merge them explicitly.
        Each merge re-solves the sketch and invalidates the point objects, so the points are fetched again every time."""
        merged = 0
        tried = set()              # a group that refuses to merge (arc centres of an offset) is tried once, not 200 times
        for _ in range(200):
            sk = P(self.sm, "ActiveSketch")
            groups = {}
            for sp in P(sk, "GetSketchPoints2") or []:
                key = (round(P(sp, "X") * 1e6), round(P(sp, "Y") * 1e6))     # 1 um grid
                groups.setdefault(key, []).append(sp)
            key = next((k for k, g in groups.items() if len(g) > 1 and k not in tried), None)
            if key is None:
                break
            tried.add(key)
            pts = groups[key]
            self.m.ClearSelection2(True)
            for sp in pts:
                sp.Select4(True, NOTHING)
            self.m.SketchAddConstraints("sgMERGEPOINTS")
            merged += 1
        self.m.ClearSelection2(True)
        return merged

    def anchor_to_origin(self):
        """FullyDefineSketch adds sizes and relative positions but does not tie a free sketch to the origin (probed), so
        tie one point here: a point at the origin gets a coincident relation, a point on a sketch axis a horizontal/
        vertical relation plus one dimension, any other point an x and a y dimension (linked by value afterwards)."""
        sk = P(self.sm, "ActiveSketch")
        pts = [(P(sp, "X") / MM, P(sp, "Y") / MM, sp) for sp in P(sk, "GetSketchPoints2") or []]
        if not pts:
            return
        pts.sort(key=lambda t: (abs(t[0]) > 1e-4 or abs(t[1]) > 1e-4, abs(t[0]) > 1e-4 and abs(t[1]) > 1e-4))
        x, y, sp = pts[0]

        def pick():
            self.m.ClearSelection2(True)
            sp.Select4(False, NOTHING)
            if not self.ext.SelectByID2("Point1@Origin", "EXTSKETCHPOINT", 0, 0, 0, True, 0, NOTHING, 0):
                raise RuntimeError("origin not selectable")
        on_x, on_y = abs(y) < 1e-4, abs(x) < 1e-4
        if on_x and on_y:
            pick(); self.m.SketchAddConstraints("sgCOINCIDENT")
        else:
            if on_x:
                pick(); self.m.SketchAddConstraints("sgHORIZONTALPOINTS2D")
            if on_y:
                pick(); self.m.SketchAddConstraints("sgVERTICALPOINTS2D")
            if not on_y:
                pick(); self.m.AddHorizontalDimension2(0, 0, 0)
            if not on_x:
                pick(); self.m.AddVerticalDimension2(0, 0, 0)
        self.m.ClearSelection2(True)

    def end_sketch(self, links=None, fully=True):
        self.merge_coincident_points()
        if not getattr(self, "_pending", []):
            self.anchor_to_origin()
        if fully:
            self.sm.FullyDefineSketch(True, True, 1023, True, 1, NOTHING, 1, NOTHING, 1, 1)
        sk = P(self.sm, "ActiveSketch")
        status = P(sk, "GetConstrainedStatus") if sk else None
        self.sm.InsertSketch(True)
        f = self.last_feature()
        f.Name = self._sk_label
        self.log.append(f"sketch {self._sk_label}: {'fully defined' if status == 3 else f'NOT fully defined (status {status})'}")
        for full, expr in getattr(self, "_pending", []):
            parts = full.split("@")
            self.eq.Add2(-1, f'"{parts[0]}@{self._sk_label}" = {expr}', True)
            self.links += 1
            self._explicit = getattr(self, "_explicit", set()) | {f"{parts[0]}@{self._sk_label}"}
        self._pending = []
        if links:
            self.link_sketch(self._sk_label, links)
        return self._sk_label

    # ------------------------------------------------------------------ parametric links
    def link_dim(self, full_name, value):
        """link one dimension to the first expression in self.expr that evaluates to value"""
        for expr, v in self.expr_table():
            if abs(v - value) < 1e-3:
                self.eq.Add2(-1, f'"{full_name}" = {expr}', True)
                self.links += 1
                return True
        self.unlinked.append(f"{full_name}={value:.3f}")
        return False

    def expr_table(self):
        return getattr(self, "_expr", [])

    def set_expr(self, table):
        """table: list of (expression string, value in mm or deg)"""
        self._expr = table

    def link_sketch(self, sketch_name, extra):
        """link every dimension owned by this sketch whose value matches an expression in the table"""
        f = self.m.FeatureByName(sketch_name)
        d = P(f, "GetFirstDisplayDimension")
        old = self._expr if hasattr(self, "_expr") else []
        self._expr = list(extra) + old
        seen = set()
        while d is not None:
            dim = P(d, "GetDimension2", 0)
            parts = P(dim, "FullName").split("@")
            name = f"{parts[0]}@{parts[1]}"
            if parts[1] == sketch_name and name not in seen and name not in getattr(self, "_explicit", set()):
                seen.add(name)
                val = P(dim, "SystemValue")
                ang = P(d, "Type2") == 3                 # swAngularDimension
                self.link_dim(name, math.degrees(val) if ang else val / MM)
            d = f.GetNextDisplayDimension(d)
        self._expr = old

    # ------------------------------------------------------------------ features
    def _named(self, f, label, what):
        if f is None:
            raise RuntimeError(f"{what} '{label}' failed")
        f.Name = label
        self.log.append(f"feature {label}")
        return label

    def extrude(self, sketch, depth, label, down=False, merge=True, depth_expr=None, draft=None, draft_expr=None):
        """draft: inward draft angle in degrees on every side wall (the section shrinks along the extrusion)"""
        self.m.ClearSelection2(True)
        self.sel(sketch, "SKETCH")
        f = self.fm.FeatureExtrusion3(True, False, down, 0, 0, depth * MM, 0, bool(draft), False, False, False,
                                      math.radians(draft or 0), 0, False, False, False, False, merge, True, True, 0, 0,
                                      False)
        self._named(f, label, "extrude")
        self._link_feat_dim(f"D1@{label}", depth, depth_expr)
        if draft and draft_expr:
            self.link_angle(label, draft, draft_expr)
        return label

    def link_angle(self, feature, value_deg, expr):
        """link the angular dimension of a feature (its name is not fixed) to an expression"""
        f = self.m.FeatureByName(feature)
        d = P(f, "GetFirstDisplayDimension")
        while d is not None:
            dim = P(d, "GetDimension2", 0)
            if abs(math.degrees(P(dim, "SystemValue")) - value_deg) < 1e-3:
                nm = "@".join(P(dim, "FullName").split("@")[:2])     # FullName ends in @<part>.Part: not valid in an equation
                self.eq.Add2(-1, f'"{nm}" = {expr}', True)
                self.links += 1
                return True
            d = f.GetNextDisplayDimension(d)
        self.unlinked.append(f"{feature}: draft angle")
        return False

    def cut(self, sketch, label, depth=None, down=True, through_both=False, depth_expr=None):
        self.m.ClearSelection2(True)
        self.sel(sketch, "SKETCH")
        if through_both:
            f = self.fm.FeatureCut4(False, False, False, 1, 1, 0.01, 0.01, False, False, False, False, 0, 0,
                                    False, False, False, False, False, True, True, True, True, False, 0, 0, False, False)
        else:
            f = self.fm.FeatureCut4(True, False, not down, 0, 0, depth * MM, 0.01, False, False, False, False, 0, 0,
                                    False, False, False, False, False, True, True, True, True, False, 0, 0, False, False)
        self._named(f, label, "cut")
        if depth is not None:
            self._link_feat_dim(f"D1@{label}", depth, depth_expr)
        return label

    def revolve(self, sketch, label, angle=360.0, midplane=False, cut=False, angle_expr=None):
        self.m.ClearSelection2(True)
        self.sel(sketch, "SKETCH")
        f = self.fm.FeatureRevolve2(True, True, False, cut, False, False, 6 if midplane else 0, 0,
                                    math.radians(angle), 0, False, False, 0, 0, 0, 0, 0, True, True, True)
        self._named(f, label, "revolve")
        self._link_feat_dim(f"D1@{label}", angle, angle_expr)
        return label

    def mirror(self, features, plane, label):
        self.m.ClearSelection2(True)
        for ft in features:
            self.sel(ft, "BODYFEATURE", append=True, mark=1)
        self.sel(plane, "PLANE", append=True, mark=2)
        f = self.fm.InsertMirrorFeature2(False, False, False, False, 0)
        return self._named(f, label, "mirror")

    def circ_pattern(self, features, n, label, n_expr=None, geometry=False):
        ax = self.y_axis()
        self.m.ClearSelection2(True)
        self.sel(ax, "AXIS", mark=1)
        for ft in features:
            self.sel(ft, "BODYFEATURE", append=True, mark=4)
        f = self.fm.FeatureCircularPattern5(n, 2 * math.pi, False, "NULL", geometry, True, False, False, False, False,
                                            1, 0, "NULL", False)
        if f is None and geometry:         # a geometry pattern refuses seeds that merge into side walls: full feature solve
            self.m.ClearSelection2(True)
            self.sel(ax, "AXIS", mark=1)
            for ft in features:
                self.sel(ft, "BODYFEATURE", append=True, mark=4)
            f = self.fm.FeatureCircularPattern5(n, 2 * math.pi, False, "NULL", False, True, False, False, False, False,
                                                1, 0, "NULL", False)
            self.log.append(f"feature {label}: geometry pattern refused, full pattern used")
        self._named(f, label, "circular pattern")
        if n_expr:
            self.eq.Add2(-1, f'"D1@{label}" = {n_expr}', True)
            self.links += 1
        return label

    def chamfer_edge_at(self, pt_mm, dist, label):
        """45 deg chamfer on the edge nearest to model point pt (mm)."""
        self.m.ClearSelection2(True)
        ok = self.ext.SelectByID2("", "EDGE", pt_mm[0] * MM, pt_mm[1] * MM, pt_mm[2] * MM, False, 1, NOTHING, 0)
        if not ok:
            raise RuntimeError(f"no edge at {pt_mm}")
        f = self.fm.InsertFeatureChamfer(4, 1, dist * MM, math.radians(45), 0, 0, 0, 0)
        return self._named(f, label, "chamfer")

    def _link_feat_dim(self, full, value, expr):
        if expr:
            self.eq.Add2(-1, f'"{full}" = {expr}', True)
            self.links += 1
        else:
            self.link_dim(full, value)

    # ------------------------------------------------------------------ checks / output
    def rebuild_check(self):
        self.m.ForceRebuild3(False)
        bad = []
        f = P(self.m, "FirstFeature")
        while f is not None:
            code = feature_error(f)
            if code:
                bad.append((f.Name, code))
            f = P(f, "GetNextFeature")
        bodies = self.m.GetBodies2(0, True) or []
        types_ = {}
        vol = 0.0
        for b in bodies:
            for fc in P(b, "GetFaces") or []:
                ident = P(P(fc, "GetSurface"), "Identity")
                types_[ident] = types_.get(ident, 0) + 1
            props = b.GetMassProperties(1.0)
            vol += props[3] * 1e9
        names = {4001: "plane", 4002: "cylinder", 4003: "cone", 4004: "sphere", 4005: "torus", 4006: "b-spline",
                 4007: "blend", 4008: "offset", 4009: "extruded", 4010: "revolved"}
        surf = ", ".join(f"{names.get(k, k)} {v}" for k, v in sorted(types_.items()))
        return dict(bodies=len(bodies), volume=vol, errors=bad, surfaces=surf, links=self.links,
                    unlinked=list(self.unlinked))

    def bbox(self):
        """model bounding box of all bodies (mm): (xmin, ymin, zmin, xmax, ymax, zmax)"""
        bs = [b.GetBodyBox() for b in (self.m.GetBodies2(0, True) or [])]
        lo = [min(b[i] for b in bs) / MM for i in range(3)]
        hi = [max(b[i + 3] for b in bs) / MM for i in range(3)]
        return tuple(round(v, 3) for v in lo + hi)

    def save(self, folder, appearance=None):
        if appearance:
            r, g, b = appearance
            self.m.MaterialPropertyValues = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8,
                                                    [r, g, b, 0.5, 0.8, 0.4, 0.3, 0.0, 0.0])
        self.m.ForceRebuild3(False)
        paths = {}
        for ext in ("SLDPRT", "STEP"):
            target = folder / f"{self.name}.{ext}"
            try:
                self.app.CloseDoc(target.name)        # a copy left open by an earlier run blocks SaveAs
            except Exception:
                pass
            if target.exists():
                target.unlink()                      # our own generated output, rebuilt from this script
            p = str(target)
            err = VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
            wrn = VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
            ok = self.ext.SaveAs(p, 0, 1, NOTHING, err, wrn)
            paths[ext] = (ok, err.value)
        return paths

    def close(self):
        self.app.CloseDoc(P(self.m, "GetTitle"))
