# Ø86 flex-stick iris: parametric SolidWorks model (proposal, 2026-11-03)

**Status:** proposal CAD. It replaces the faceted FreeCAD build in `../cad/`, which is kept for reference only.
No existing project file was changed. Modelled: crown, guide plate, 4 sticks, 4 bridges, 4 cam pins and cradle v5 (face gear,
hub, posts). The tumbler and screws are not modelled.

**Print-ready revision (2026-11-04):** printable teeth, flat crown floor, cradle v5, posts moved off the M4 counterbore, thicker
pocket walls. See `../PRINT_GUIDE.md` for the print files, the changes and what is still unverified.

## What "parametric" means here
- **Feature trees:** every part is a SolidWorks feature tree made of planes, sketches, extrudes, revolves, cuts, mirrors and
  circular patterns.
- **Exact geometry:** every face is analytic (plane, cylinder or cone). The crown cam is an equation-driven curve. There
  are no meshes and no faceted polylines.
- **Fully defined sketches:** all **30 sketches created here are fully defined** (SolidWorks status 3), checked by
  `sketch_status.py`. The 15 imported sketches of the v4.3E cradle history stay under-defined (status 2).
- **Global variables:** every sketch and feature dimension is linked to a global variable in *Tools > Equations*.
  The globals are the dict `G` in `build_iris86.py`; each part carries the same set.
- **Fixed constants:** pattern counts for the 4 sticks and 3 posts and the 360° pattern spans are fixed. The tooth and
  flute counts are linked to `n_teeth` and `n_flute`.
- **How to change a value:** edit a global in SolidWorks and rebuild, or edit `G` and rerun the script.

| Part | Sketches | Linked dims | Volume (mm³) | Mass, solid PLA 1.24 g/cm³ (assumed) |
|---|---|---|---|---|
| `iris86_stick` (×4) | 4 | 24 | 3 358 | 4.2 g |
| `iris86_bridge` (×4) | 6 | 27 | 1 301 | 1.6 g |
| `iris86_pin` (×4) | 1 | 4 | 43 | Ø3 steel dowel or printed |
| `iris86_plate` | 7 | 25 | 13 215 | 16 g |
| `iris86_crown` | 5 | 34 (+ cam curve driven by `r_pin0`, `u_max`, `a_cam`) | 29 266 | 36 g |
| `iris86_cradle` | 7 new | 32 | 30 543 | 38 g |

**Flex tests (`inspect_part.py`):** change one global, rebuild, check volume and errors, then restore. Every case rebuilds
with no errors:

| Part | Globals flexed |
|---|---|
| Stick | `H`, `rho`, `stick_h`, `fx`, `fcx`, `fcy` |
| Bridge | `a_bridge`, `rb_out`, `fcx`, `fcy`, `t_bridge`, `d_csk` |
| Pin | `z_crown`, `d_pin` |
| Plate | `u_max`, `af_hex`, `d_hub_boss`, `h_head`, `d_cbore`, `lift`, `t_floor` |
| Crown | `u_max`, `a_cam`, `r_pin0`, `w_cam`, `n_teeth`, `t_floor`, `h_tooth`, `r_t0` |
| Cradle | `n_teeth`, `h_tooth`, `d_hub`, `af_spigot`, `r_post` |

## Assemblies and interference (`interference.json`)
- **Placement:** components are placed by transform and fixed. Each state is a kinematic snapshot, not a mated mechanism.
- **Saved files:** `iris86_open.SLDASM` / `.STEP` (crown 1.5°) and `iris86_closed.SLDASM` / `.STEP` (crown 67.5°).
- **Detection settings:** SolidWorks interference detection, with coincident faces not counted as interference.

| State | u (mm) | Crown | Lift | Interferences found |
|---|---|---|---|---|
| open, locked | 0.09 | 1.5° | 0 | 4 × pin ↔ bridge, 0.584 mm³ each |
| half, locked | 2.07 | 34.5° | 0 | same |
| closed, locked | 4.05 | 67.5° | 0 | same |
| lifted at 0° | 0 | 0° | 1.2 mm | same |
| lifted at 70° | 4.2 | 70° | 1.2 mm | same |

- **The only overlap is the designed press fit:** Ø3.0 pin in a Ø2.95 hole, 2.5 deep.
  Hand check: π/4·(3.0² − 2.95²)·2.5 = 0.58 mm³.
- **No other part touches in any state.** That includes the pins in the crown cam slots over the full 70°, the sticks in
  the plate slots, and the bridges under the lifted crown.
- **Clearances:** this run does not measure minimum gaps. The FreeCAD build reported them for the same geometry, see
  `../cad/README.md`.

## Files
| File | Content |
|---|---|
| `build_iris86.py` | Globals `G`; one builder per part plus `build_asm` (states, interference, SLDASM/STEP) |
| `swkit.py` | Thin SolidWorks API layer: sketching in mm, point merging, origin anchoring, FullyDefineSketch, linking dimensions to globals, features, save |
| `inspect_part.py` | Lists dimensions (linked or numeric) and runs flex tests: `inspect_part.py iris86_stick H=2.6mm` |
| `sketch_status.py` | Constrained status of every sketch in the given parts |
| `render_views.py` | `renders/*.png`: open and closed, iso and top views; parts with reference geometry hidden |
| `parts/` | `iris86_{stick,bridge,pin,plate,crown,cradle}.SLDPRT` + `.STEP` |
| `export_stl.py`, `export_coupons.py` | `stl/`: fine STLs and the 2 tooth test rings |
| `build_print_iris86.py` | Overhang check and Orca projects → `print/` |
| `check_tooth_mesh.py`, `check_tooth_gcode.py` | Tooth overlap with a positive control; tooth tips present in the G-code |

**Rebuild** (from a short working directory, SolidWorks MCP venv; about 6 min in total):

```bash
cd "$TEMP" && "C:/Users/poulv/AppData/Local/SolidWorksMCP/venv/Scripts/python.exe" "<this folder>/build_iris86.py"
```

Arguments: `stick bridge pin plate crown cradle asm`. With no arguments it builds everything. The crown needs about 3 min on
its own, so run the build in the background. **Never kill a run:** it leaves the sketch snap preferences off.

## SolidWorks API gotchas found here (SW 2025, late-bound COM)
- **`SketchManager.AddToDB = True` makes `FullyDefineSketch` do nothing.** It returns 0 and the sketch stays
  under-defined. Draw through the solver instead (`AddToDB = False`).
- **With the solver on, snaps and inference move geometry.** The 0.5 mm stick offsets snapped onto neighbouring points and
  the stick volume went from 3 358 to 4 105 mm³. The script turns user preferences 10, 60, 61, 95, 249 and 266–280 off
  while it runs and restores them afterwards.
- **With snaps off, segment ends at the same coordinates stay separate points.** Merge them with `sgMERGEPOINTS`, one group
  at a time: each merge invalidates the point objects.
- **`FullyDefineSketch` does not tie a free sketch to the origin.** Anchor one point first (coincident, H/V relation or
  x/y dimensions).
- **`GetConstrainedStatus`: 3 = fully defined, 2 = under-defined.** Not 2 = fully defined.
- **Preference 10 (input dimension value) opens a modal Modify box** on every `AddHorizontalDimension2`, which blocks COM.
- **Global variables work inside equation-driven curves** (`"r_pin0"`, `pi`, `t`). The curve range can be an expression.
- **Late binding:** `MathUtility.CreateTransform` needs `_FlagAsMethod`; `EditRebuild3` and `GetInterferences` need `P()`.
- **`SaveAs` does not overwrite a file that is open or locked.** Delete the target first.
- **`sgMERGEPOINTS` can refuse a group** (arc centres of an offset). Without a guard the loop repeats it up to 200 times and looks
  like a hang.
- **`Dimension.FullName` ends in `@<part>.Part`,** which is not valid in an equation. Keep the first two fields.
- **`FeatureExtrusion3` draft:** argument 8 on, argument 10 False = inward, argument 12 the angle in radians.
- **Geometry patterns are refused** for seeds that merge into side walls: use a full pattern.
- **`Equations` reports error code 1 on the first rebuild** of the crown. It is gone on reopening, and all flex tests run clean.
- **OrcaSlicer CLI exits with -13** when the output path is too long: slice in `%TEMP%`, then copy.

## Not modelled
Screws (M2 × 6 countersunk, M3 × 10 pan head), PTFE tape, tumbler.

## Plate fastening: pan-head M3 (decided 2026-11-03)
The first version used a countersunk M3. Its 1.3 mm cone broke into the 1.6 mm hex recess and left a 0.9 mm ring under the
head. The pan head replaces it.

**Constraint:** the plate top (Y52.5) is the tumbler base plane, so the head cannot stand proud. A pan head needs about
2.4 mm (ISO 7045 M3: dk 5.6, k 2.4, **assumed**, check the screw bought), and the 2.5 mm plate has no room for that over
the hex recess.

**Solution:**
- **Centre boss under the plate:** Ø20 (`d_hub_boss`), down to Y46.7, the same height as the post bosses. It is also a
  fourth up-stop for the lifted crown, contacting the crown floor over R8.3–10.
- **Hex recess** (AF13.2, 1.6 deep) in the bottom of the boss. Corner wall: 2.38 mm.
- **Counterbore:** Ø6.2 × 2.6 from the top, so the head sits 0.2 mm below the tumbler plane. The web under the full head
  face is **1.6 mm** (was a 0.9 mm ring).
- **Screw length:** M3 × 10 still engages about 8.4 mm in the hub.

**Interface change for the cradle hub (modelled in cradle v5, not yet in `PROJECT_STATE.md`):**
- the hub shoulder moves from Y50.0 to **Y46.7**;
- the top of the hex spigot moves from Y51.6 to **Y48.2** (hex recess top Y48.3);
- so the hub becomes 3.3–3.4 mm shorter. The Ø16 hub still passes the R8.3 crown bore.
- **Not verified:**
  - stick stiffness and stress across the print layers (FEA);
  - FDM fit of the 0.1 mm pocket and plate play;
  - the 0.05 mm press-fit interference;
  - a print test.
