"""FreeCAD: import the v4.1 master STEP and write one STL per solid in assembly coordinates.

Usage: freecadcmd fc_tess.py  (paths via env SB_STEP, SB_OUT)
"""
import os
import FreeCAD
import Import
import Mesh
import MeshPart

step = os.environ["SB_STEP"]
out = os.environ["SB_OUT"]
os.makedirs(out, exist_ok=True)

doc = FreeCAD.newDocument("sb")
Import.insert(step, doc.Name)
doc.recompute()

index = []
n = 0
for obj in doc.Objects:
    if not hasattr(obj, "Shape") or obj.Shape.isNull():
        continue
    if obj.TypeId not in ("Part::Feature", "Part::FeaturePython"):
        continue
    shape = obj.Shape.copy()
    # global placement (Part::Feature inside App::Part containers)
    try:
        shape.Placement = obj.getGlobalPlacement()
    except Exception:
        pass
    for k, solid in enumerate(shape.Solids):
        mesh = MeshPart.meshFromShape(Shape=solid, LinearDeflection=0.05, AngularDeflection=0.15, Relative=False)
        # parent chain label for identification
        parents = []
        for p in obj.InListRecursive:
            if p.TypeId == "App::Part":
                parents.append(p.Label)
        name = f"s{n:03d}.stl"
        mesh.write(os.path.join(out, name))
        bb = solid.BoundBox
        index.append(f"{name}\t{obj.Label}\t{'/'.join(parents)}\t{bb.XMin:.1f},{bb.XMax:.1f}\t{bb.YMin:.1f},{bb.YMax:.1f}\t{bb.ZMin:.1f},{bb.ZMax:.1f}\t{solid.Volume:.0f}")
        n += 1

with open(os.path.join(out, "index.tsv"), "w", encoding="utf-8") as f:
    f.write("\n".join(index))
print("solids:", n)
