# Mechanical — STATUS (2026-11-23)

## Current state
- **CAD v4.4** (current base, `scripts/build_smartbottle_v4_4.py`, record `v4_design_review.md` §14): new Part 5 + Part 4 with the
  v4.3E cradle E + sleeve D72.0 and the v3.0 diffuser. Kit 12 × 12 switch + cap side-mounted (cap axis +X, Y 7.3, drop-in from above,
  U-slot Ø11.8, cap 0.3 below the surface at its rim); groove removed (rubber feet); battery pocket shifted −2 X; USB-C pocket with
  1 × 1 chamfers, socket nose under a lintel (board in nose-first), window 10 × 4; E-6 ledges (1.5 air under the PCB); wire well,
  IMU/switch trough, ring-capacitor pocket; Part 4 holes A (−12, 18) Ø6, B (−12.7, −26.4) Ø8, IMU (23, −11.35) Ø3.5, tie 2 × Ø2.2.
  **0 interferences; gaps 0.350 / 0.400 / 1.000 / 1.000; all floor holes ≥ 95 % over a Part 5 cavity** (`exports/v4.4/build_log.txt`).
- **Print file:** `print/SB_PLA_X1C_part4_part5_v44.gcode.3mf` (X1C, PLA, Part 5 upside down, no support): **2 h 33 min 50 s, 65.77 g**.
- **v4.3E** cradle/sleeve/gauges stay current (§13); its Part 4/5 (= v4.2) are superseded by v4.4. **v4.2 collet = fallback**.
- **CAD is not frozen** (sleeve lock iteration ongoing). **Build target: Tier 0 by 2026-12-01** (PROJECT_STATE §2.5).
- **Fixings:** M5 × 10 fixed end, M4 × 10 ×2 live end (O40 closed).
- Measured COTS: only the kit switch + cap (user, 2026-11-23). Everything else `assumed`. Result of the 10-28 print day not recorded (O45).

## Open tasks
| # | Task | Trigger |
|---|---|---|
| V4.4-1 | Print `SB_PLA_X1C_part4_part5_v44`; check TP4056 nose-first fit + cable latch, switch drop-in + cap feel/recess, ring cap fit, tie loop over the HX711 | print done |
| V4.4-2 | Pin layout of the switch (12.5 × 5.0 assumed): if the pins are not on ±Z rows, rotate the switch 90° (pin zones are 2.8 deep, ±7.2 wide) | caliper |
| V4.4-3 | E-6 vent grille not added (wall reinforced instead); try Orca negative parts if B8 shows > 50 °C | B8 log |
| V4.4-4 | Renders for slides: `exports/v4.4/inspection/`; `presentation/cad_infographics/` still v2-era | before next presentation |
| O39 | Grip element for the v4.2 collet fallback (H1 violated without it) | user (buy) |
| O45 | Record the 10-28 results in `print/TEST_SHEET_v4.3E.md` | user, now |
| E-1…E-4 | Sleeve: gauge → `--tumbler-od`, lock fit, detent, drip path (§13.8) | prints |
| O44 | Wiring fit: v4.4 gives each bundle a path; decide after the harness is built on the v4.4 Part 5 | user |
| O5 | Insert coupon → Spredsert pilot | after plate B |
| B0 / O2 | Measure the load cell (holes, thread, cable exit) and the HX711 height (tie loop needs ≈ 1 mm above it) | now |
| O4 / N1v | Retune 0.35/0.4 stops to the measured deflection at 1 kg | first Part 4 + cell |
| O1 | Qi RX PCB pocket | Tier 2 only |

**Measure (calipers → `cots_components.md`):** tumbler OD · load cell + deflection · LED ring · HX711 height · ESP32-C3 ·
TP4056 PCB thickness + socket width/height/overhang · TW102050 + PCM length · switch pin layout · 220 µF ring cap (was 470 µF; pocket unchanged) · Spredsert.

## Hard-won facts / gotchas
- win32com resolves 0-arg members as property-gets: use `P(obj, name)`, never add `()` blindly.
- Sketch mapping: Top-type (x,y)→(X,−Z); Front-type (x,y)→(X,Y); Right-type (x,y)→(−Z,Y); Right offset planes go +X.
- **SolidWorks STL export shifts the part to positive coordinates**: re-centre before probing sections.
- **FeatureCut4 direction is unreliable when the sketch plane is inside material**: use `cut_checked` with a volume window that the
  wrong direction cannot hit (v4.4 does this for every pocket).
- `assemble()` puts the component **origin** at (x, y, z) (it re-inserts after AddComponent5's bbox-centre placement).
- `InsertHelix(Clockwise=True)` = LEFT-hand → use False. `ref_plane` reverse=True lands at 0: only positive offsets.
- **Never run a second SolidWorks script while a build is running.** Part names ≤ 35 chars. `AddToDB = True`.
- Run SolidWorks scripts with the SolidWorksMCP venv python from `%TEMP%`; trimesh/shapely only in `C:\Python314\python.exe`
  (no `rtree`: `section().polygons_full` and ray casts fail; build polygons from `section().discrete` with shapely).
- **Part 5 prints upside down**: anything hanging from a pocket floor (ribs, bosses) prints in air. Use ledges/steps instead.
- **Orca:** `--arrange` rotates objects by arbitrary angles and the X1C G-code uses G2/G3 arcs: G-code geometry checks must parse
  arcs and fit the rotation. `--rotate-x` crashes (pre-rotate with trimesh). Range + organic tree support fails → `tree_hybrid`.
  Check layer tops per object. `--arrange` ignores a patched-in brim → `shift`.
- The v3 `COTS_TP4056_Module` block (17.3 × 28.15) is not the user's module: use `COTS_TP4056_USBC_v44`.
- Team: wires soldered directly to boards (no Dupont), no fine SMD; Spredserts are press-in.

## Key files
- Record: `v4_design_review.md` (§13 concept E, **§14 v4.4**) · Print spec: `custom_parts_dfm.md` · Tests: `print/TEST_SHEET_v4.3E.md`
  · COTS: `cots_components.md`.
- Scripts: `build_smartbottle_v4_4.py` (steps `cots part5 part4 asm measure holes`), `build_print_projects_v4_4.py` (Part 4 + 5
  plate + wall-line count); `build_smartbottle_v4_3E.py` (cradle E, sleeve, gauges), `build_print_projects_v4_3E.py`; v4.2 fallback
  scripts; libraries `build_smartbottle_v3/v4/v4_1.py`, `build_print_aids_v4_1.py`.
- CAD: `cad_models/SmartBottle_v4.4_*`, `SmartBottle_v4.3E_*`, `SmartBottle_v4.2_*`; COTS placeholders `cots/COTS_Tactile12_Cap`,
  `cots/COTS_TP4056_USBC_v44`; exports `exports/v4.4/` (+ `inspection/` renders), `v4.3E/`, `v4.2/`; history `archive/`.
