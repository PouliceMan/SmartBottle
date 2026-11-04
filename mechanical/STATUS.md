# Mechanical — STATUS (2026-11-03)

## Current state
- **CAD v4.3E = concept E** (current, `scripts/build_smartbottle_v4_3E.py`, record `v4_design_review.md` §13): rigid PLA cup cradle
  (bore Ø79, wall 3.5) + swappable crush-rib sleeve per tumbler OD (8 ribs, 0.25 interference, twist-lock lugs, 0.4 play) +
  9 gauge rings Ø70.0–74.0. Uses the v4.2 Part 4, Part 5 and the v3.0 diffuser. **0 interferences; gaps 0.350 / 0.400 / 1.000 /
  1.000** (`cad_models/exports/v4.3E/build_log.txt`). Default tumbler Ø72.0 *(assumed)*. **v4.2 collet = fallback**, files untouched.
- **CAD is not frozen** (user 2026-11-03): the sleeve lock is still being iterated with Claude; the Python pipeline stays.
- **Build target: Tier 0 by 2026-12-01** (PROJECT_STATE §2.5): base assembled with the real tumbler, battery, USB-C charging at 1 A,
  weighing + tare + ring. Qi = Tier 2 (coil not fitted in Tier 0).
- **Fixings:** M4/M5 screws in hand → M5 × 10 fixed end, M4 × 10 ×2 live end (O40 closed). The M3-only study is history.
- **2026-11-03 docs updated (no geometry changed):** 1 A thermal note (E-6), tare switch 12 × 12 (E-7), O44 wiring option,
  stale Part 5 row fixed (`v4_design_review.md` §2), new test/assembly sheet `print/TEST_SHEET_v4.3E.md`.
- **Result of the 2026-10-28 print day is not recorded (O45).** No COTS part measured yet (`assumed`).
- Folder cleanup Phase B done 2026-11-03 (single `archive/`, README there); v4.3E 13/13 and v4.2 15/15 components resolve.

## Open tasks
| # | Task | Trigger |
|---|---|---|
| O45 | Record the 10-28 results (which plates printed, gauge ratings, gaps, sleeve fit) in `print/TEST_SHEET_v4.3E.md` | user, now |
| E-1 | Gauge rings → `--tumbler-od`; T4 2 L-bottle hang (≈ 20 N) + hand insertion; re-hang after 1 week (creep) | plates B/C printed |
| E-2 | Sleeve-lock fit (pad 0.2, lug 0.3/0.5 clearances are guesses) → `PAD_CLEAR` / `SLOT_CLEAR`; lock iteration ongoing | first fit |
| E-3 | No detent against a CW unlock twist; add a 0.3 bump if the sleeve unlocks in use | T4 |
| E-4 | Drip path cup floor → Ø4.5 holes (T5, 50 mL pour); silicone dab on the screw heads if needed | T5 |
| E-6 | **Next CAD round:** TP4056 at 1 A (0.8–2.0 W) → 1.5 rib stand-offs under the PCB, vent grille next to the USB-C window, no PLA on the IC. Accept: B8 pocket floor + Part 4 floor underside ≤ 50 °C (R20). Interim: lift the PCB on spacers; vents may be tried as Orca negative parts | measure module height |
| E-7 | **Next CAD round:** enlarge the Part 5 switch pocket for the kit 12 × 12 switch (O37) | measure switch body + plunger |
| O44 | Wiring fit in Ø86 × 14 (**option, not decided**): open electronics bay / Part 5 14 → 20 mm / connector between Part 4 and 5. Build the harness on a printed Part 5 first | user |
| — | Post-print: lap the boss, feeler-gauge 0.35 / 0.40 / 1.0 / ≥ 0.9 (O9); tape-shim or sand to suit | after plate A |
| O5 | Insert coupon → Spredsert (press-in) pilot for Part 4 | after plate B |
| B0 | Measure the load cell: holes per end, through/blind, thread (M4/M5?), positions (Z 20/35 assumed) | now |
| O2 | HX711 module L × W × H incl. wiring (pocket 4 vs 5 mm, C11) | measure now |
| O4 / N1v | Fixed-end stiffness; retune 0.35/0.4 stops to the measured deflection at 1 kg | first Part 4 + cell |
| O1 | Qi RX PCB pocket | Tier 2 only |
| — | Slides in `presentation/cad_infographics/` are v2-era: regenerate from v4.3E | before next presentation |
| — | Optional cleanup (needs OK): unused COTS models, dead v1 scripts, `v3_design_review.md` → `archive/docs/` | user |

**Measure (calipers → `cots_components.md`):** tumbler OD at 17–25 mm above its base · load cell + deflection at 1 kg ·
LED ring · HX711 incl. wiring · ESP32-C3 with headers · GY-521 axis · TP4056 height incl. USB-C + connector offset ·
TW102050 incl. PCM · kit 12 × 12 tare switch · Spredsert.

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
- **Files that must stay in `cad_models/`:** `SmartBottle_v3.0_Part2_DiffuserRing.SLDPRT` (used by v4.2 + v4.3E) and
  `SmartBottle_v4.1_Part1_Cradle.SLDPRT` (v4.2 `m4check`). v3/v4/v4.1 builders are libraries; do not run their own `main()`.
- **Orca CLI:** `--rotate-x` crashes (pre-rotate with trimesh). Layer ranges in `Metadata/layer_config_ranges.xml`, object id =
  1-based position in `3D/3dmodel.model`. Range + organic tree support fails → `tree_strong`. Check layer tops **per object**.
- **H2S Generic PLA plates are volumetric-flow-bound (12 mm³/s):** time ∝ extruded volume; thicker layers save little.
- Cradle print frame: key undersides z 5.0, boss face 12.70, relief ceilings 14.0, floor underside 17.0, cup floor 20.0, rim 50.0.
- TP4056 pocket (X ±9.25, Z 13–41.5, Y 7.8–14) lies under the live end: 2.0 PLA + ≈ 6 air to the cell (Y 22); the overload pad
  (Z 20–32) is the only PLA column above it. Order-of-magnitude: a PCB lying on PLA sees ≈ 100 K/W → can exceed 50 °C at 1 A.
- Team capability: wires soldered directly to boards (no Dupont), no fine SMD; Spredserts are press-in (no heat-set tool needed).

## Key files
- Record: `v4_design_review.md` (§12 all-PLA, **§13 concept E**, §13.8 E-6/E-7/O44) · Print spec: `custom_parts_dfm.md` ·
  Tests + assembly: `print/TEST_SHEET_v4.3E.md` · COTS: `cots_components.md`.
- Scripts: `build_smartbottle_v4_3E.py` (current CAD), `build_print_projects_v4_3E.py` (plates A/B/C, `--sleeve`); v4.2:
  `build_smartbottle_v4_2.py`, `build_print_projects.py`; libraries `build_smartbottle_v3/v4/v4_1.py`, `build_print_aids_v4_1.py`.
- CAD: `cad_models/SmartBottle_v4.3E_*`, `SmartBottle_v4.2_*`; exports `cad_models/exports/v4.3E/` + `exports/v4.2/`;
  print `print/`; history `archive/` (README). Proposals (other session, do not edit here): `proposals/`.
