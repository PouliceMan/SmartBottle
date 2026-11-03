r"""
iris86_drawings.py — section drawings of the Ø86 iris sub-assembly from out/iris86_sections.json (made by the FreeCAD build).
Writes out/iris86_section_AA.png (vertical section through stick 0's mid-axis, open vs fully closed) and
out/iris86_plan_sections.png (horizontal cuts at the pad, plate, bridge and crown-floor levels, open).
Run: C:\Python314\python.exe iris86_drawings.py
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import PathPatch
from matplotlib.path import Path as MPath

OUT = Path(__file__).resolve().parent / "out"
S = json.loads((OUT / "iris86_sections.json").read_text(encoding="utf-8"))
COL = {"crown": "#7F77DD", "plate": "#9a9890", "stick": "#1D9E75", "bridge": "#D4911F", "pin": "#444444", "m2": "#444444",
       "m3": "#444444"}


def colour(part):
    for k, c in COL.items():
        if part.startswith(k):
            return c
    return "#999999"


def draw(ax, wires):
    by_part = {}
    for w in wires:
        by_part.setdefault(w["part"], []).append(w["pts"])
    for part, loops in by_part.items():
        verts, codes = [], []
        for pts in loops:
            if len(pts) < 3:
                continue
            verts += pts + [pts[0]]
            codes += [MPath.MOVETO] + [MPath.LINETO] * (len(pts) - 1) + [MPath.CLOSEPOLY]
        if verts:
            ax.add_patch(PathPatch(MPath(verts, codes), facecolor=colour(part), edgecolor="black", lw=0.4, alpha=0.85))
    ax.set_aspect("equal")
    ax.autoscale_view()


fig, axs = plt.subplots(1, 2, figsize=(14, 6.5))
for ax, (state, title) in zip(axs, (("open", "open (crown 0°)"), ("closed", "fully closed (crown 70°, u 4.2 mm)"))):
    draw(ax, S[state])
    ax.set_xlim(-46, 46)
    ax.set_ylim(40, 84)
    ax.axhspan(67.5, 79.5, xmin=0, xmax=1, color="#378ADD", alpha=0.07)
    ax.text(-45, 80.5, "contact pad band", fontsize=8, color="#185FA5")
    ax.set_title(f"Section A-A through stick 0 / stick 2 mid-axes — {title}", fontsize=10)
    ax.set_xlabel("X (mm)")
    ax.set_ylabel("Z = assembly height (mm)")
    ax.grid(lw=0.3, alpha=0.4)
fig.tight_layout()
fig.savefig(OUT / "iris86_section_AA.png", dpi=170)

fig, axs = plt.subplots(2, 2, figsize=(12, 12))
for ax, sec in zip(axs.flat, S["plan"]):
    draw(ax, sec["wires"])
    ax.set_xlim(-45, 45)
    ax.set_ylim(-45, 45)
    ax.set_title(f"Plan cut at Z {sec['z']:.1f} ({sec['label']}), open", fontsize=10)
    ax.grid(lw=0.3, alpha=0.4)
fig.tight_layout()
fig.savefig(OUT / "iris86_plan_sections.png", dpi=150)
print("drawings written")
