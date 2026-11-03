# Mechanical — STATUS (2026-11-03)

## Current state
- **CAD v4.3E = concept E** (current, `scripts/build_smartbottle_v4_3E.py`, record `v4_design_review.md` §13): rigid PLA cup cradle
  (bore Ø79, wall 3.5) + swappable crush-rib sleeve per tumbler OD (8 ribs, 0.25 interference, twist-lock lugs, 0.4 play) +
  9 gauge rings Ø70.0–74.0. Uses the v4.2 Part 4, Part 5 and the v3.0 diffuser. **0 interferences; gaps 0.350 / 0.400 / 1.000 /
  1.000** (`cad_models/exports/v4.3E/build_log.txt`). Default tumbler Ø72.0 *(assumed)*. **v4.2 collet = fallback**, files untouched.
- **2026-11-03 Phase B folder cleanup done:** one archive `mechanical/archive/` (README there), v4.0 / v4.1 CAD and exports v1–v4.1
  archived, slides/renders moved to `presentation/cad_infographics/` + `presentation/renders/`, ASA/TPU profiles and the
  2026-10-28 operator sheet archived, empty `cad_specs/` and two stale SolidWorks lock files sent to the Recycle Bin (33 moves +
  6 trashes in `_Meta/MOVE_LOG.txt`). `cad_models/` top level: 40 → 27 files. **No geometry changed.**
- **SolidWorks check after the cleanup:** v4.3E assembly 13/13 components and v4.2 assembly 15/15 resolved, 0 missing, 0 open
  errors/warnings (opened read-only via COM).
- Print set (all PLA, `print/`): v4.3E plates `SB_PLA_H2S-A_cradleE`, `-B_part5_diffuser_coupon_gauge1`, `-C_part4_sleeve_gauge`,
  sleeve `SB_PLA_H2S_sleeve_D720`; v4.2 set `SB_PLA_H2S-11_*`, `SB_PLA_X1C_*`. Times/checks: `custom_parts_dfm.md` §1.3/§1.5.
  **Result of the 2026-10-28 print day is not recorded yet.** No COTS part measured yet (`assumed`).

## Open tasks
| # | Task | Trigger |
|---|---|---|
| E-1 | Gauge rings on the tumbler → `--tumbler-od`; T4 pull-out ≥ 20 N + hand insertion; re-test after 1 week (creep) | plates B/C printed |
| E-2 | Sleeve-lock fit (pad 0.2, lug 0.3/0.5 clearances are guesses) → `PAD_CLEAR` / `SLOT_CLEAR` | first fit |
| E-3 | No detent against a CW unlock twist; add a 0.3 bump if the sleeve unlocks in use | T4 |
| E-4 | Drip path cup floor → Ø4.5 holes (T5); silicone dab on the screw heads if needed | T5 |
| D2/E-5 | M3 vs M4/M5 (O40). Live-end M3 nut needs a Part 4 pad notch (not in v4.2 Part 4) | user |
| — | Post-print: lap the boss, feeler-gauge 0.35 / 0.40 / 1.0 / ≥ 0.9 (O9) | after plate A |
| O5 | Insert coupon → Spredsert pilot for Part 4 | after plate B |
| B0 | Measure the load cell: holes per end, through/blind, thread, positions (Z 20/35 assumed) | now |
| O1/O2 | Qi RX PCB pocket; HX711 module L × W × H incl. wiring | measure now |
| O4 / N1v | Fixed-end stiffness; retune 0.35/0.4 stops to the measured deflection at 1 kg | first Part 4 + cell |
| O18 | Thermal interposer / vent slots between Qi coil + LiPo and the load cell | with electronics |
| — | Slides in `presentation/cad_infographics/` are v2-era: regenerate from v4.3E | before next presentation |
| — | Optional cleanup (needs OK): unused COTS models in `cad_models/cots/`, dead v1 scripts (`audit_cad_geometry.py`, `capture_component_views.py`, `export_neutral_cad.py`, old `Sydkorea\` paths), `v3_design_review.md` → `archive/docs/` | user |

**Measure (calipers → `cots_components.md`):** tumbler OD at 17–29 mm above its base · load cell + deflection at 1 kg ·
LED ring · HX711 incl. wiring · ESP32-C3 with headers · GY-521 axis · TP4056 USB-C offset · TW102050 incl. PCM · Qi coil + RX PCB · tare switch · Spredsert.

## Hard-won facts / gotchas
- win32com resolves 0-arg members as property-gets: use `P(obj, name)`, never add `()` blindly.
- Sketch mapping: Top-type (x,y)→(X,−Z); Front-type (x,y)→(X,Y); Right-type (x,y)→(−Z,Y). Z-up revolve: `revolve_zup` (v4.2).
- **SolidWorks STL export shifts the part to positive coordinates** (bbox min = 0): re-centre before probing sections.
  Face probes in SolidWorks (`GetFaces` + `GetBox`) are authoritative for positions.
- **FeatureCut4 direction is unreliable when the sketch plane is inside material.** Cut from a boundary face where the wrong side
  removes nothing, or use a revolve cut / `cut_checked`. A revolve cut exactly tangent to a face fails: offset 0.05.
- `InsertHelix(Clockwise=True)` = LEFT-hand → use False. `ref_plane` reverse=True lands at 0: only positive offsets.
- `AddComponent5` places the **bbox centre** (`assemble()` re-inserts to put the origin in place). `GetBodies2(0)` = part space.
- **Never run a second SolidWorks script while a build is running** (shared session → "No active sketch").
- Long paths: PNG/STEP fail near 260 chars → part names ≤ 35 chars. `AddToDB = True` or short lines fail.
- Run SolidWorks scripts with the SolidWorksMCP venv python from `%TEMP%`; trimesh/shapely only in the system `python`.
- `app.GetDocumentDependencies2(path, True, True, False)` lists an assembly's stored part paths without opening it; all v4.x
  parts have no external references of their own.
- **Files that must stay in `cad_models/`:** `SmartBottle_v3.0_Part2_DiffuserRing.SLDPRT` (used by v4.2 + v4.3E) and
  `SmartBottle_v4.1_Part1_Cradle.SLDPRT` (opened by the v4.2 `m4check` step). v3/v4/v4.1 builders stay in `scripts/` as libraries;
  do not run their own `main()` (would recreate `exports/v3|v4|v4.1`).
- PowerShell: `mv` is a built-in alias and beats a user function named `Mv` — name helpers `DoMove` etc.
- **Orca CLI:** `--rotate-x` crashes (pre-rotate with trimesh). Layer ranges in `Metadata/layer_config_ranges.xml`, object id =
  1-based position in `3D/3dmodel.model`. Range + organic tree support fails → `tree_strong`. Check layer tops **per object**.
- **H2S Generic PLA plates are volumetric-flow-bound (12 mm³/s):** time ∝ extruded volume; thicker layers save little.
- Cradle print frame: key undersides z 5.0, boss face 12.70, relief ceilings 14.0, floor underside 17.0, cup floor 20.0, rim 50.0.
- Under the load-cell outer holes (Z ±35) only ≤ 2.2 of PLA lies above the diffuser/flange (Y 19.8). Nothing can hang below the cell there.

## Key files
- Record: `v4_design_review.md` (§12 all-PLA, **§13 concept E**) · Print spec: `custom_parts_dfm.md` · COTS: `cots_components.md`.
- Scripts: `build_smartbottle_v4_3E.py` (current CAD), `build_print_projects_v4_3E.py` (plates A/B/C, `--sleeve`); v4.2:
  `build_smartbottle_v4_2.py`, `build_print_projects.py`; libraries `build_smartbottle_v3/v4/v4_1.py`, `build_print_aids_v4_1.py`;
  slide scripts `build_presentation_infographics.py`, `build_hardware_stack_diagram.py`, `generate_exploded_view.py` → `presentation/cad_infographics/`.
- CAD: `cad_models/SmartBottle_v4.3E_*`, `SmartBottle_v4.2_*`; exports `cad_models/exports/v4.3E/` (new parts only, see README there)
  + `exports/v4.2/` (Parts 2/4/5); print `print/`; history `archive/` (README).
- Proposals (other session, do not edit here): `proposals/`.
