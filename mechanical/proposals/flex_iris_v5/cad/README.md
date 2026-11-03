# Ø86 flex-stick iris: 3D sub-assembly model (proposal, 2026-11-03)

> **Superseded (2026-11-03) by the parametric SolidWorks model in `../cad_sw/`.** This FreeCAD build is made of faceted
> polyline solids and is not parametric. Keep it only for its clearance table; use `../cad_sw/` for CAD work.

**Status:** proposal CAD, built headless in FreeCAD 1.1.3 from the clash-checked 2D geometry of `../flex_iris_v5_model.py`.
No existing file was changed. Only the iris sub-assembly is modelled; the cradle, hub, posts and tumbler are not.

## Why only Ø86 was modelled
- **The comparison version would not be Ø88.** A version with no tilt at all needs its drive at the pad height, outside the
  tumbler. Laid out properly, that needs about **Ø92–96** and a second drive level.
- **For a base used every day, Ø86 wins.** Diameter and part count matter more than the leaning that the larger version removes,
  and the Ø86 changes below bring the tilt down to a small effect.

## What changed from `../flex_iris_v5_design.md`
- **Stick and bridge are one rigid unit.** Each foot sits in a 1.4 mm pocket in a 3.0 mm bridge and is held by one countersunk
  M2 × 6 from below. The unit holds the 2.5 mm guide plate with **0.1 mm play**.
- **Longer tilt lever:** the tilt couple acts between the stick's outer bottom edge (R41.0, on the plate top) and the bridge's
  inner edge (on the plate underside). Both bearing lines get PTFE tape. The lever is now **17.4 mm (was 7.7)**.
- **Stick section:** inner 45° base chamfer of 1.5 mm; outer flare of 1.3 mm tapering out by 15 mm (trimmed to R41.0);
  inner face relieved 0.5 mm outside the pad (15–27 mm above the plate); 45° lead-in at the top.
- **Crown lift reduced** from 1.5 to 1.2 mm (teeth 0.9 deep) to make room for the thicker bridge.

| Tilt check (`iris86_checks.txt`) | Pad centroid 21 mm | Pad centroid 12 mm |
|---|---|---|
| Vertical couple per stick | 43 N | 28 N |
| Tilt at the pad from the 0.1 mm play | 0.12 mm | 0.07 mm |
| Extra crown-turning friction, PTFE (dry PLA) | **14 %** (36 %) of the clamp | 9 % (23 %) |

## Stack (Z = assembly height)
| Z (mm) | Element |
|---|---|
| 42.1–43.0 | Crown teeth (z120, 90° V) |
| 43.0–45.5 | Crown floor (cam disc) |
| 46.7 | Underside of the plate bosses = crown up-stop when lifted 1.2 mm |
| 46.9–49.9 | Bridges |
| 50.0–52.5 | Guide plate |
| 52.5–80.5 | Sticks |
| 81.0 | Crown rim |

## Verification
- **Solids:** all valid.
- **3D clash check** (`out/iris86_interference.txt`), pairwise solid intersection of every part:
  - states checked: crown at 0°, 35° and 70°, locked and lifted;
  - result: **no clashes**;
  - intended contacts excluded: pins in their press holes, screws in their countersinks and pilots.

| Smallest gap | Value |
|---|---|
| Stick ↔ crown wall, open | 0.40 mm |
| Stick ↔ neighbouring stick, closed | 1.81 mm |
| Bridge ↔ bridge | 2.19 mm |
| Bridge ↔ lifted crown floor | 0.20 mm |
| Pin ↔ cam-slot wall | 0.15 mm |
| Bridge ↔ plate | 0.10 mm (the designed play) |

- **One gap the 2D check missed:** the feet below the plate came within 0.16 mm of the crown wall. They are now trimmed to R41.0
  like the rest of the stick.
- **Mass** (solid PLA, upper bound): crown 33 g, plate 15 g, 4 sticks 17 g, 4 bridges 6 g.

## Files
| File | Content |
|---|---|
| `iris86_geometry.py` | Makes the 2D outlines and stack heights from the v5 model; runs the tilt check → `iris86_parts.json`, `iris86_checks.txt` |
| `iris86_build_freecad.py` | Builds the solids; exports STEP/STL, runs the clash check, writes the section data and the viewer mesh |
| `iris86_viewer_build.py` | → `out/iris86_viewer.html` (three.js, mesh embedded) |
| `iris86_drawings.py` | → `out/iris86_section_AA.png`, `out/iris86_plan_sections.png` |
| `out/iris86_assembly_open.step` | All 23 parts with names, crown at 0° (opens in SolidWorks) |
| `out/{crown,guide_plate,stick,bridge}.step/.stl` | One file per unique part, in its assembled position |

**Rebuild:** run the scripts in this order from a short working directory (see `CLAUDE.md`):
1. `C:\Python314\python.exe iris86_geometry.py`
2. `set IRIS_DIR=<this folder>`, then `"C:\Program Files\FreeCAD 1.1\bin\freecadcmd.exe" iris86_build_freecad.py` (≈15 min,
   mostly the clash check)
3. `C:\Python314\python.exe iris86_viewer_build.py`
4. `C:\Python314\python.exe iris86_drawings.py`

**Viewer:** browsers block local module scripts, so serve the `out/` folder and open `/iris86_viewer.html`. There is a
`.claude/launch.json` entry, `iris86-viewer`, on port 8765.

## Gotchas found while building (FreeCAD 1.1.3)
- `MeshPart.meshFromShape` segfaults on the toothed crown; use `shape.tessellate()` with `Mesh.Mesh`.
- A faceted polygon outline that coincides with a true cylinder (floor R43 vs wall R43) makes the crown solid invalid. Keep the
  polygon inside the cylinder.
- A clockwise outline extrudes to a negative-volume solid; check `Volume < 0` and call `reverse()`.

## Not modelled or not verified
- **Not modelled:** cradle v5 (hub, posts, face-gear ring); the pre-lean of the pad; thread geometry; PTFE tape.
- **Not verified:** stick stiffness and the stress across the print layers (FEA); FDM tolerances of the teeth and the slots; a
  print fit test.
