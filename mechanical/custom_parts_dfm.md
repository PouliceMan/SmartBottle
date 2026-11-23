# Custom Parts — DFM & Print Specification (CAD v4.3E concept E + v4.2, all-PLA from 2026-10-26)

**Concept E (v4.3E) is the current print set: §1.5 and "Part 1E / 1S / gauge" below.** Post-print tests and assembly:
`print/TEST_SHEET_v4.3E.md`. The v4.2 collet sections (Part 1, 1B, hard constraints H1–H4, 1C/1D, Appendix A) remain valid for
the collet alternative only.

Geometry source: `scripts/build_smartbottle_v4_3E.py` (concept E cradle, sleeve, gauge rings, assembly) and
`scripts/build_smartbottle_v4_2.py` (all other parts, test parts; it imports the v4.1/v4 builders and
`build_print_aids_v4_1.py`) and `v4_design_review.md` (§2 features, §3 gaps, §9 v4.1, §11 v4.2 changes, **§12 all-PLA decision**, **§13 concept E**).
This file holds only manufacturing data: printer, material, orientation, slicer settings, fits and checks.
All dimensions in mm. Heights are **measured from the bed in print orientation**. *(assumed)* = not yet confirmed by a print.

## 1. Printers, material, slicer

**User decision 2026-10-26: every printed part is PLA.** No ASA (H2S No.14) and no TPU (X1C No.01–02). The former ASA and TPU
specifications are superseded. Their sliced projects and the ASA/TPU filament profiles are kept in `archive/print/` (see §1.3).

| Lab printer (PLA-locked) | Our parts |
|---|---|
| **H2S No.11–13** | 1 Cradle + 1B Collar (one plate, 3 h 48); groove/flex test coupon (T2-PLA) |
| **one X1C No.03–10** | 1 Cradle + 1B Collar, 3 h-slot variant `SB_PLA_X1C_cradle_collar` (2 h 38, §1.3.1) |
| **X1C No.03–10** | Insert test coupon, 2 Diffuser (natural/translucent), 4 Mid-chassis, 5 Baseplate |
| — | 1C grip ring, 1D floor tray, 5F foot ring: **no printed design decided** (TPU not allowed); proposal in `v4_design_review.md` §12.2 |

- **Slicer: OrcaSlicer 2.4.2** (Bambu Studio 02.08.02.61 as fallback; both have X1C + H2S profiles). Start from the
  lab printer's system profile + *Generic PLA* filament profile, 0.4 nozzle *(assumed, O20)*, **0.20 layers, 0.20 first layer**.
  Filament profiles: `print/profiles/f_pla.json` (X1C only) and `f_pla_h2s.json` (H2S, 2 variants; 220 °C nozzle, 55 °C textured plate, 12 mm³/s).
- Walls ≥ 1.6 (4 perimeters), overhangs ≤ 45° unless listed below. PLA as stocked (no drying step).
- **Seams:** *aligned* or painted seam, never on a thread flank, a finger outer face or a finger tip. Cradle: paint it inside
  the skirt / on a slit edge. Collar: on the outer face, not on the internal thread.
- **Sliced projects live in `mechanical/print/`** (`<name>.gcode.3mf`, one per plate), built headlessly by
  `scripts/build_print_projects.py` from the STLs + `print/profiles/*.json`. The STL export folder stays CAD-only.
  Re-run the script after any CAD change; do not hand-edit the projects except to inspect them in the GUI.

### 1.1 STL up-axis → rotation on import (SolidWorks exports are Y-up; Orca is Z-up)
All files are in `cad_models/exports/v4.2/`. `build_print_projects.py` applies these rotations itself, because Orca's `--rotate-x` crashes.

| STL | Up-axis | Rotation in Orca | Result on the bed |
|---|---|---|---|
| `SmartBottle_v4.2_Part1_Cradle.STL` | Y | **+90° about X** | skirt drip land down, fingers up |
| `SmartBottle_v4.2_Part1B_ClampCollar.STL` | Y | **+90° about X** | thread end down |
| `SmartBottle_v3.0_Part2_DiffuserRing.STL` (re-exported into v4.2) | Y | **+90° about X** | flat |
| `SmartBottle_v4.2_Part4_MidChassis.STL` | Y | **+90° about X** | floor down |
| `SmartBottle_v4.2_Part5_Baseplate.STL` | Y | **−90° about X** | **upside down** (top face on the bed) |
| `SmartBottle_v4.2_TestCoupon_Inserts.STL` | **Z** | none | plate down, pilots open at the bed |
| `SmartBottle_v4.2_TestCoupon_Groove.STL` | **Z** | none | band down, fingers up |
| `..._Part1C_GripRing`, `..._Part1D_FloorTray` (Y), `..._Part5F_FootRing`, `..._TestRing_OD770/772/774` (Z) | — | — | TPU geometry; not in the PLA set (§12.2) |

After rotating, check in Orca that the intended face is on the bed ("Lay on face" if needed).

### 1.2 Orca features we rely on
- **Polyholes** (`hole_to_polyhole`) for the Ø4.2 insert pilots and the M4 Ø4.5 / M5 Ø5.5 holes.
  **The coupon and Part 4 must be sliced with identical hole settings** (polyholes on/off, X-Y hole compensation,
  printer class, filament) or the coupon result does not transfer.
- **Precise wall** (`precise_outer_wall`) on threaded parts.
- **Per-object X-Y hole / contour compensation** (`xy_hole_compensation`, `xy_contour_compensation`) to tune the
  collar ↔ cradle thread without re-CADing.
- **Height-range modifier** (per-object layer height over a Z band) for the two off-grid critical faces. The range's object id is
  the 1-based position in `3D/3dmodel.model`. **Orca refuses a range on an object with organic tree support**, so the cradle uses
  `support_style = tree_strong`.
- **Support:** the H2S cradle uses `tree(auto)` + `tree_strong`, threshold 15°, build-plate-only, 3 top interface layers (§1.4); the
  X1C project uses `tree_hybrid` with 2 interface layers (§1.3.1). With build-plate-only, the floor support cannot reach the thread.
  `normal(auto)` fails in the Orca 2.4.2 CLI (exit −101) **only together with build-plate-only**; with build-plate-only off it slices
  (orchestrator trial 2026-11-15). It is not used: a grid block is harder to get out past the bayonet keys.
- **Calibration menu:** tolerance test; flow and pressure advance for Generic PLA on the H2S before the cradle plate.

### 1.3 Sliced projects (Orca 2.4.2 CLI, rebuilt 2026-10-26; 0.20 Standard, 0.4 nozzle, Textured PEI)
Times are Orca's *total estimated time*, which includes the printer's start sequence. Wall_loops 4, gyroid 30 % unless noted.
The check column is now verified **per object** in the G-code (`build_print_projects.py` reports layer tops per object).

| Project (`mechanical/print/`) | Printer | Time | Filament | Check from the G-code |
|---|---|---|---|---|
| `SB_PLA_X1C_insert_coupon` (O5) | X1C No.03–10 | 20 min 54 s | 4.21 g | polyholes on |
| `SB_PLA_H2S-11_groove_coupon` (T2-PLA) | H2S No.11–13 | 18 min 33 s | 5.07 g | groove ledge 6.2, root top 9.4 and flank top 10.0 are layer tops; no support; brim outer_only 5 |
| `SB_PLA_H2S-11_cradle_collar` (Parts 1 + 1B) | H2S No.11–13 | **3 h 48 min 12 s** | **85.10 g** (68.63 cm³, 35 % infill) | **cradle** layers 12.5/12.6/**12.7**/12.8/12.9 (boss face); groove 45.2 / 48.4 / 49.0 on layer tops; support top z 16.8. Collar: no support, no brim (PLA auto brim) |
| `SB_PLA_X1C_cradle_collar` (Parts 1 + 1B, **3 h slot**, built 2026-11-15, §1.3.1) | one X1C No.03–10 | **2 h 37 min 49 s** (model 2 h 30 min 26 s) | **79.98 g** (64.50 cm³; 3 walls, 15 %) | **cradle** layer tops 5.0, 9.0, 12.5/12.6/**12.7**/12.8/12.9, 14.0, 17.0, 45.2, 48.4, 49.0; `tree_hybrid` support top z 16.8. **Collar** 0.20 to z 10.6, 0.28 from 10.6 to 30.2, no support |
| `SB_PLA_X1C_part4` | X1C No.03–10 | 59 min 38 s | 26.65 g | layer tops 7.5 / **7.65** / 7.8; 17.4 is on the 0.2 grid |
| `SB_PLA_X1C_part5_diffuser` | X1C No.03–10 | 1 h 48 min 47 s | 45.64 g (diffuser 100 %) | Part 5 10.5 prints as 10.4/10.6 (not critical) |

Build all with `build_print_projects.py` (no project names = this PLA set). **Fixed 2026-10-26:** the cradle projects built on
10-19 (ASA) and 10-22 (PLA) put the 12.4–13.0 @0.10 range on the **collar**. The cradle boss face would have printed at 12.6/12.8,
not 12.70; the old plate-level check could not see this. Those runs used organic tree support (Orca's `default` style); the switch
to `tree_strong` is the main reason the plate time dropped from 4 h 40 to 3 h 48. Check the support under the boss in the GUI preview.

**Archive (`archive/print/`, superseded 2026-10-26, do not print):** `SB_ASA_H2S-14_cradle_collar` (also has the range-on-collar bug),
`SB_ASA_H2S-14_groove_coupon`, `SB_TPU_X1C-01_liner_testplate`, `SB_TPU_X1C-01_ring_tray_footring`. The definitions are kept in
`ARCHIVED` in the script and are built only when named.

### 1.3.1 X1C 3 h slot, 2026-11-15: `SB_PLA_X1C_cradle_collar` (v4.2 collet on one X1C, target ≤ 2 h 40)
No CAD change; same v4.2 STLs. Settings are the result of the orchestrator's X1C trial slices (the times below are from those trials,
Orca 2.4.2 CLI). Baseline: the H2S project settings on the X1C give **3 h 32** (cradle alone 2 h 38, collar alone 1 h 01).

| Lever | Setting | Saving / evidence |
|---|---|---|
| Support | `tree_hybrid` + 2 top interface layers (was `tree_strong` + 3), still threshold 15°, build-plate-only | Largest lever. Cradle at 3 walls / 15 %: 1 h 37 without support vs 2 h 30 with `tree_strong`, so the support under the floor (11.5 cm³) cost 53 min. With `tree_hybrid`: cradle alone 1 h 57. A `normal(auto)` grid (build-plate-only off) is 6 min faster still but was not chosen: harder to remove past the bayonet keys |
| Walls / infill / shells | 3 wall loops (was 4), 15 % gyroid (was 35 %), 3 top / 2 bottom shell layers (shell thickness 0) | ≈ 12 min. The 3 mm floor becomes a sandwich. The fingers are 1.8 thick and print as 2 loops per face with either wall count: finger section unchanged |
| Layer height (ranges) | cradle skirt 0.2–5.0 @0.24 and 5.0–9.0 @0.25; collar 10.6–30.2 @0.28; cradle 12.4–13.0 @0.10 kept | ≈ 9 min. Key underside 5.0 and key top 9.0 stay layer tops. Collar band = plain tube + 20° cone (cone step ≈ 0.10 radial instead of 0.07). **Not** used on the collar thread (z ≈ 2–10.5: at 0.28 the 29° flanks would overhang more than a line width), the cradle thread band (z 20–30), the finger root (z 30) or the fingers |
| Plate content | cradle + collar only | With the groove coupon added the plate is 2 h 48, so the coupon is not on it |

**Verified in the built G-code (2026-11-15):** header `Bambu Lab X1 Carbon 0.4 nozzle`, Generic PLA, Textured PEI, bed 256 × 256.
Per object: collar 0.20 steps to z 10.6, 0.28 steps 10.6 → 30.2, one 0.20 layer to 30.4; cradle 0.24 to 5.0, 0.25 to 9.0, 0.20 to 12.4,
0.10 to 13.0, 0.20 to 50.0. Support extrusion z 0.2–16.8, none above. The tree support has its own ≈ 0.28 layer pitch, so the
script's "layer tops near" list for the cradle also shows support-only levels (e.g. 4.952, 5.232); they are not model layers.

**Plate layout (script key `shift`):** Orca's `--arrange` left 2.4 mm between the two walls and ran the cradle's 8 mm brim through the
collar's first layer (0.73 mm line to line). The project therefore moves the collar by (+5.0, +8.7) mm after the arrange step. Result in
the G-code: wall gap 12.45 mm between outer-wall line centres (≈ 12.0 surface to surface), cradle brim ↔ collar first layer ≥ 5.25 mm,
all extrusion inside X 55.9–197.7 / Y 37.8–215.5, nothing in the X1C front-left exclusion zone (X 0–18, Y 0–28).
The shift is a fixed offset: if the arranged positions ever change, re-check these numbers.

**Consequences and risks that stay open:**
- **Gate H3 (coupon first) is not met for this print**: the first finger flex test happens on the cradle itself. Flex gently first.
- **No grip element exists** (O39 O-ring not bought). Bare PLA finger tips contact at Ø76, so a Ø72 tumbler needs ≈ 2.0 mm of finger
  deflection, ≈ 47 MPa (orchestrator figure; consistent with ≈ 24 MPa per mm in the table under "PLA cradle + collar"): **violates H1**.
- Tumbler OD still unmeasured. Times are Orca estimates and exclude the real heat-up and calibration.
- 3 walls / 15 % on the cradle are below the general 4-wall rule (§1); accepted for the slot, as on the v4.3E cradle (§1.5).

### 1.4 Cradle support, verified in the G-code (2026-10-26, tree_strong; H2S project)
- **Under the live-end boss (12.70, footprint X ±5.4 × Y −38.4…−15.3):** tree support from z 0.2, with support-interface
  layers from 11.66 to **12.5**. The gap to the boss face is 0.2, so expect some interface marking. Lap the face.
- **Floor underside (17.0):** interface layers 15.98–16.8.
- **Bayonet keys:** their undersides are at **z 5.0** (2 × 6 mm², 2 mm radial ledges off the skirt inner wall). They get no support, which is acceptable for a 2 mm ledge. Check the key underside after printing (the 1.0 down gap).
- **z 14.0 (2 × ~22 mm²)** = ceilings of the skirt relief channels (1.4 radial) → no support, acceptable.
- **Brim** (verified on layer 1 on 2026-10-22, settings unchanged): ≈ 7.8 mm outside the drip land (setting 8). Not verified: the
  elephant-foot 0.1. Check in the GUI.

### 1.5 Print set for 2026-10-28: concept E on 3 × H2S No.11–13 (PLA, ≤ 3 h per printer)
Script: `scripts/build_print_projects_v4_3E.py` (system python; plates `A B C`, or `--sleeve <D>`). Profiles `m_h2s.json`, `p_h2s.json`
(0.20 Standard), `f_pla_h2s.json` (Generic PLA @BBL H2S, max 12 mm³/s), Textured PEI. Common overrides as in §1.3 (4 walls, gyroid 30 %,
precise wall). Operator sheet (2026-10-28, archived): `archive/print/TODAY_2026-10-28.md`.
**Result of the 2026-10-28 print day: not recorded (O45).** Which plates printed, gauge ratings, gaps and sleeve fit are unknown;
record them with `print/TEST_SHEET_v4.3E.md`. Times are Orca's *total estimated time*; it includes the simulated
start G-code (≈ 5.6 min = total − model time), but not the real heat-up or the H2S's own calibrations. Target ≤ 2 h 45 per plate.

| Plate / project (`mechanical/print/`) | Parts | Est. total (model) | Filament | Layer heights | Per-object G-code checks |
|---|---|---|---|---|---|
| **A** `SB_PLA_H2S-A_cradleE` → No.11 | concept E cradle | **2 h 44 min 06 s** (2 h 38 min 30 s) | **66.2 g** (53.4 cm³ incl. support) | 0.20; **0.10 at 12.4–13.0** (range on the cradle, object 1); **0.28 at 23.4–50.0** | layer tops 5.0 (key undersides), 9.0, 12.5/12.6/**12.7**/12.8/12.9 (boss face), 14.0, 17.0 (floor underside), 20.0 (cup floor), 23.4 (pocket ceiling), 50.0 (rim); tree_strong support top z 16.8 |
| **B** `SB_PLA_H2S-B_part5_diffuser_coupon_gauge1` → No.12 | Part 5 (upside down), diffuser (100 %), insert coupon (O5), gauge rings D70.0/70.5/71.0/71.5 | **2 h 37 min 40 s (2 h 32 min 04 s)** | **60.9 g (49.1 cm³)** | 0.20 | Part 5 4.0, 6.2 on layer tops (10.5 is not, not critical); no support |
| **C** `SB_PLA_H2S-C_part4_sleeve_gauge` → No.13 | Part 4, sleeve D72.0, gauge rings D72.0/72.5/73.0/73.5/74.0 | **2 h 23 min 54 s (2 h 18 min 17 s)** | **60.8 g (49.0 cm³)** | 0.20; **0.15 at 7.2–7.8** on Part 4 | Part 4 7.5/**7.65**/7.8 (overload-stop face), 5.0, 5.8, 8.0, 17.4; sleeve 1.2 (floor) and 29.8 on layer tops; the crest-band ends 18.3 / 26.3 fall between layers (18.2/18.4, 26.2/26.4): not critical, the rib ends are tapered |
| (on demand) `SB_PLA_H2S_sleeve_D720` | sleeve alone | 48 min 46 s (43 min 10 s) | 20.3 g | 0.20 | as plate C |

**Speed levers used (in the brief's order), never on the critical faces, keys or gaps:**
1. Layer height: 0.28 on the plain cup wall above the pocket ceiling (plate A, z 23.4–50.0). It saved only ≈ 4 min, because the plates
   are **volumetric-flow-bound** (12 mm³/s for Generic PLA): time scales with extruded volume, not with the layer count.
2. Fewer walls/infill: plate A cradle **3 wall loops** (was 4) and **15 % gyroid** (was 35 % in v4.2). The cup wall is 3.5 thick, so
   3 loops per face + infill still fill it. The stressed features (keys 2 × 3, boss) are blocks. The 1.6 skirt section at the relief
   channels gets 3 loops + gap fill. 4 loops would give 2 h 48 min (over the target).
3. Moved parts: 4 of the 9 gauge rings went from plate C to plate B (C was 2 h 57 min with all 9).
Not used: changes to the filament flow limit (lab PLA not characterised), support density (no effect on tree_strong).

**Hole settings:** plates B and C both use polyholes + Arachne on the H2S, so the insert-coupon result (B) transfers to Part 4 (C) (§1.2).
The coupon is no longer sliced on the X1C, so do not compare it with the 10-26 X1C coupon.

**Bed fit / no overlap:** all three plates fit the 340 × 320 H2S bed (`--arrange`). The G-code shows no extrusion lines of different
objects closer than ≈ 2.4 mm (line centres) from z 1.0 up.

## Part 1E — concept E cradle (PLA, H2S No.11–13, plate A)

| Item | Spec |
|---|---|
| File | `exports/v4.3E/SmartBottle_v4.3E_Part1_Cradle.STL` (Y-up; +90° about X → skirt drip land down, rim up). Ø86 × 50 (assembly Y 22–72) |
| Unchanged from v4.2 | drip land + 8 mm brim, elephant foot 0.1, tree_strong support (build-plate-only, 15°, 3 interface layers), boss face **z 12.70** with the 12.4–13.0 @0.10 range, keys at z 5.0–9.0, relief ceilings z 14.0, floor underside z 17.0. Lap the boss face after printing |
| New | cup wall 3.5 (bore Ø79.0) to z 50; floor top z 20.0; **pocket ceilings z 23.4** (1.2 flat overhang, unsupported); entry slots and thumb notches open upward; rim chamfers. No thread, no slits, no scallop |
| Fits | sleeve pads 0.2 radial in the Ø79 bore; lugs 0.3 radial / 0.5 tangential in the pockets, 0.4 axial. Keys/gaps as v4.2: 0.4 up, 1.0 down, overload 0.35 (Part 4) |

## Part 1S — sleeve + sizing-gauge rings (PLA, plates B/C, or alone)

| Item | Spec |
|---|---|
| Files | `SmartBottle_v4.3E_Sleeve_D<od>.STL`, `SmartBottle_v4.3E_Gauge_D700 … D740.STL` (Y-up, bottom face = 0; +90° about X → floor/bottom on the bed) |
| Settings | **Arachne**, 4 walls (the 1.6 ring = 4 perimeters), 100 % infill, no support, sleeve elephant foot 0.15 (0.4 bottom chamfer as well) |
| Geometry | v4_design_review.md §13.2. Ribs: crest at z 18.3–26.3 (sleeve), 45° end below, lead-in 3.5 above (9.8° from vertical). All printable without support |
| Gauge code | notches in the top edge: **0 = D70.0, 1 = D70.5 … 8 = D74.0**. The notched side = printed top = lead-in side → push it over the tumbler base first |
| Rebuild for the real tumbler | `python build_smartbottle_v4_3E.py --tumbler-od <D>` (SolidWorksMCP venv, from %TEMP%): SLDPRT/STEP/STL + `print/SB_PLA_H2S_sleeve_D<D×10>.gcode.3mf` in ≈ 3.5 min. Options `--interference 0.15` (softer), `--no-print` |

---

## Part 1 — Cradle (PLA, H2S No.11–13)

| Item | Spec |
|---|---|
| Envelope | Ø86 × 50 (assembly Y 22–72) |
| Orientation | +90° about X: skirt drip land on the bed, fingers up, thread axis vertical. |
| Bed contact | Only the **1.0 mm drip land** (258 mm²). **Brim 8 mm**; elephant-foot compensation **≤ 0.1** on this part so the land stays a sharp edge but is not eaten away. |
| Support | `tree(auto)`, **tree_strong**, 15° threshold, **build-plate-only**, 3 top interface layers (see §1.4). Supports the floor underside (**17.0**) and the live-end boss (**12.70**). The thread is never supported, because its male lower flanks are 33° from horizontal and build-plate-only cannot reach them. Keys (z 5.0) and relief ceilings (14.0) are short ledges and print unsupported. |
| Modifier | **Height range 12.4–13.0 at 0.10 layers** on the cradle, so the boss face lands on 12.70 (12.5/12.6/12.7). |
| Settings | 4–5 perimeters, 30–40 % gyroid. Fingers 1.8 thick → 100 % perimeters. Precise wall on. |
| Post-print | **Lap the boss underside flat** (sandpaper on glass) to remove support-interface marks (≈0.1–0.2), which would otherwise shift the cradle against the load cell and change the 0.4 bayonet gap and 1.0 floor gap. Then feeler-gauge in the assembly: **bayonet key top ↔ leg ceiling 0.4**, cradle floor ↔ Part 4 rim 1.0. |
| Critical | Finger root stress in PLA: see **hard constraints** below. Slits 1.6 wide must stay open. |
| v4.2 groove | **Grip-ring groove** inside the finger tips. Root Ø77.2, 0.6 deep, which leaves the finger 1.2 thick locally (stress ≈0.5 of the root stress). Print z **45.2–49.0**: flat ledge at 45.2, straight root to 48.4, 45° flank to 49.0, and a 1.0 land at the tip. It prints without support. Keep the ledge free of elephant foot and strings. What goes into the groove is open (§12.2, e.g. a COTS O-ring). |
| v4.2 M4 | **Head counterbores Ø7.9 × 4.2** (print z 15.8–20.0, below the floor top). **O31 head passage:** a vertical scallop of R3.75 around the outer screw (Z 35) runs from the tip down to the floor, at most 0.75 deep into the bore (the finger is 1.05 and the band 1.25 thick there). Fit the M4 screws **before** whatever goes into the groove. |
| Fits | Keys 2 × 3 in Part 4 keyways: 0.4 up, 1.0 down, ~1.0 tangential. Skirt to Part 4 OD 1.0 radial; relief channel to load-cell corner 0.9. |

## Part 1B — Clamp collar (PLA, H2S No.11–13, same plate as the cradle)

| Item | Spec |
|---|---|
| Envelope | Ø86 × 30.5 |
| Orientation | +90° about X: thread end on the bed. |
| Support | **None.** The internal thread flanks are 29° from horizontal and the 20° cone is 20° from vertical; both print unsupported. Auto support off for this object. |
| Off-grid | 10.5 and 30.5 are off the 0.2 grid — not critical, no modifier. |
| Critical | Wall at the thread 1.7. Flank clearance ~0.45 per flank; lead-in counterbore 1.6. Tune with per-object X-Y hole compensation. Low risk in PLA (stiff ring loaded in hoop stress). |
| Test | Must run 2 full turns onto a test cradle by hand before the full stack is printed. |

## PLA cradle + collar — HARD CONSTRAINTS (2026-10-26; were "fallback conditions" on 2026-10-22)

ASA was chosen only because PETG was unavailable (PROJECT_STATE 2026-10-12), not for heat or UV. PLA is now the only material, so
the conditions below are **design constraints that must be met**, not notes for a fallback. All material values are *(assumed)*
generic printed-filament values, not datasheet values.

**Finger-root check (cradle).** Assumptions: cantilever finger with a fixed root, tip deflection δ, t = 1.8, L = 20; fingers print
vertically, so root bending stress acts **across the layers** (interlayer strength governs). PLA E ≈ 3.5 GPa *(assumed)*,
PLA interlayer strength ≈ 30–40 MPa *(assumed)*. Root strain ε = 3tδ/(2L²), σ = Eε.

| Case | δ (mm) | ε | σ (MPa) | Verdict |
|---|---|---|---|---|
| Full collar travel | 2.2 | 1.5 % | ≈ 52 | **Above** interlayer strength: the collar must never run to the end stop |
| Tumbler Ø73 | 0.5 | 0.34 % | ≈ 12 | OK |
| Tumbler Ø72 | 1.0 | 0.68 % | ≈ 24 | OK (limit) |
| Tumbler Ø71 | 1.5 | 1.0 % | ≈ 36 | Not allowed |

δ = (contact ID − D_tumbler)/2 + the squeeze of whatever sits in the groove. For the v4.2 contact ID of 74, that is (74 − D)/2.
**Refinement (2026-10-26):** the table puts the load at the tip (L = 20). The tumbler contact is at the groove, Y 69.9, i.e. a = 17.9 from
the root (`proposals/tpu_liner_redesign.md` §4.1). For a deflection δ_c imposed there, σ = 3Eδ_c·t/(2a²) ≈ **30 MPa at δ_c = 1.0**
(not 24). That is the low end of the assumed interlayer strength, so H1 has little margin. The H3 flex test decides.

| # | Hard constraint | How it is verified |
|---|---|---|
| H1 | **Finger deflection at the tumbler contact at snug ≤ 1.0 mm** (σ ≈ 24–30 MPa); aim for ≤ 0.8. With contact ID 74 this means **tumbler OD ≳ 72 mm** (T3, measured 25–29 mm above its base). A smaller tumbler needs a smaller contact ID, e.g. a thicker O-ring (§12.2), not more collar travel. | T3 + the chosen groove insert |
| H2 | **Collar snug only.** Never to the shoulder stop. Put this in the assembly/user instructions. | T4 |
| H3 | **T2-PLA flex test passes:** on `SB_PLA_H2S-11_groove_coupon`, flex each coupon finger inward ≈ 1–1.5 mm by hand × 10 and inspect every slit root. **Any whitening or crack → no PLA cradle (design must change).** | before the cradle plate |
| H4 | Use limits: Tg ≈ 55–60 °C *(assumed)*, so no hot drinks against bare plastic, no dishwasher, no hot car. Creep under the clamp → re-tighten the collar (snug) when the grip loosens. Brittle on drops (fingers, thread). | user instructions |

**Fit consequences:** PLA shrink ≈ 0.2–0.3 % *(assumed)*. The groove root (CAD Ø77.2) comes out ≈ 0.15–0.25 smaller, so size the
groove insert on the PLA coupon (T2-PLA). The 0.9 skirt ↔ load-cell clearance (O9) is less at risk than in ASA (less warp).

**Order of tests:** (1) print `SB_PLA_H2S-11_groove_coupon` → H3 flex test, fit the groove-insert candidates; (2) measure the tumbler OD
(T3) → H1; (3) only if H1 and H3 pass: print `SB_PLA_H2S-11_cradle_collar`.

## Parts 1C / 1D / 5F — former TPU parts (not printable as specified; decision pending)

TPU is not allowed (2026-10-26). These STLs stay in `exports/v4.2/` but are **not in the print set**. Proposed PLA-only or COTS
replacements: `v4_design_review.md` §12.2.

| Part | v4.2 geometry (unchanged) | Function that must be replaced |
|---|---|---|
| 1C Grip ring | ID 74.0 / OD 77.2 × 3.0 in the finger-tip groove | the only tumbler contact: compliance + friction; folds to pass the Ø76 tip opening |
| 1D Floor tray | OD 75.8 in the Ø76 bore, floor 1.0, rim 1.0 × 5.0 | covers the M4 heads, cushions the tumbler, catches drips |
| 5F Foot ring | R37.95–40.35 × 1.6 in the R38–40.5 × 1.2 underside groove, 0.4 proud | non-slip foot |

## Test parts

| Part | Printer | Spec / test |
|---|---|---|
| `SmartBottle_v4.2_TestCoupon_Groove` (Z-up) | H2S No.11–13 (PLA) | 3 mm band plus 12 fingers × 8 mm, with the exact CR-1 groove (Ø76 bore, root Ø77.2, ledge at z 6.2). **H3 flex test**; fit the groove-insert candidates (§12.2). Accept the insert that stays seated upside down and gives the contact ID needed for H1. |
| TPU test rings OD 77.0/77.2/77.4 | — | **Dropped** (TPU). |

## Part 2 — Diffuser ring (v3.0 geometry, PLA)

| Item | Spec |
|---|---|
| File | `exports/v4.2/SmartBottle_v3.0_Part2_DiffuserRing.STL` (re-exported from the unchanged v3.0 SLDPRT, 2026-10-19; watertight). |
| Material | Natural/translucent PLA *(assumed)*. A laser-cut clear PMMA ring is an alternative. |
| Envelope | Ø86 / Ø72 × 3, 1.5 × 45° TIR prism on the outer top edge |
| Orientation | +90° about X, flat. 100 % infill, or 0 % infill with many perimeters for even light. |
| Note | Part 4 clamps it on a 0.8 mm land only (R36–36.8): keep the bore edge clean (elephant-foot compensation on). |

## Part 4 — Mid-chassis (PLA)

| Item | Spec |
|---|---|
| Envelope | Ø79 × 24, Ø70 spigot |
| Orientation | +90° about X: floor on the bed. No support. |
| Modifier | **Overload-stop face** (up-facing 120 mm² pad near the live end) is at **7.65**, off the 0.2 grid (would print at 7.6 → gap 0.40, not 0.35). **Height range 7.2–7.8 at 0.15 layers** (7.35/7.5/7.65/7.8); everything else stays on grid. Verified per object 2026-10-26. |
| Bridges | Keyway leg ceiling at **17.4** (on grid, bridged; defines the 0.4 lift-off gap). M5 head seat (Ø10 counterbore step at **5.0**) is a bridge. |
| Overhang | **Diffuser clamp face** = underside of the 1.8 flat flange land at **5.8**: an unsupported flat overhang. Check flatness; scrape/sand droop. |
| Post-print | Feeler-gauge **overload gap 0.35** and **lift-off gap 0.40** (± 0.05; shim/sand to suit). Check the M5 seat bridge and the clamp face (O4: single-M5 stiffness). |
| Inserts | 4 × AMTEC Spredsert M3 × 5 into Ø4.2 × 6 pilots (opening at the bed) at (±21.6, ±20.9). Final pilot Ø from the coupon (O5). Polyholes as for the coupon. |
| Fixed end | One M5 × 10 from below (Ø5.5 clearance, Ø10 × 5 counterbore); the wall window carries the moment (O4). M4/M5 in hand since 2026-11-03 (O40 closed); the M3-only study is history. |

## Part 5 — Baseplate (PLA)

| Item | Spec |
|---|---|
| Envelope | Ø86 × 14 |
| Orientation | **−90° about X: upside down** (top face on the bed). |
| Bridges | Pocket floors become **bridges of 18.5–23** (LiPo pocket floor at 10.5, HX711 at 4.0, TP4056 at 6.2). Fine in PLA with Orca's bridge detection; **no support, but bridged**, not "support-free". Qi recess is then on top (no 49 mm bridge). |
| Off-grid | 10.5 and 12.5 — not critical, no modifier. |
| Critical | 2.0 between the Qi recess and the battery pocket. M3 hole ↔ HX711 pocket 1.9, switch floor 1.6. **TP4056 at 1 A (0.8–2.0 W, 2026-11-03):** the module PCB must not lie flat on the PLA pocket floor and no PLA may touch the IC. Until E-6 (stand-offs + vent, `v4_design_review.md` §13.8) is in the CAD, lift the PCB on two ≈ 1.5 mm spacer strips under its edges (e.g. cut from a print brim, IC area kept free) if the pocket depth allows (measure the module height first), and run B8 (pocket floor ≤ 50 °C, R20). |
| Next CAD round | E-6 1.5 rib stand-offs + vent grille next to the USB-C window (a test can use Orca negative parts) · E-7 switch pocket for the kit 12 × 12 switch (measure first) · O44 wiring-fit option, not decided |
| Pockets | LiPo 56 × 22 × 10.5 · TP4056 18.5 × 28.5 × 6.2 · HX711 36 × 23 × 4 *(assumed envelope)* · switch 8 × 8 × 11.2. |
| Ports | USB-C window 9.5 × 4 (+Z), button port Ø7.2 (+X): check against the real TP4056 and switch. |
| Foot | Underside groove R38–40.5 × 1.2. What goes into it is pending (§12.2: COTS O-ring or adhesive rubber feet). Keep it ≤ ≈ 1 mm proud so the Qi coupling distance does not grow. |

## Insert test coupon (PLA) — print first (O5)

| Item | Spec |
|---|---|
| File | `SmartBottle_v4.2_TestCoupon_Inserts.STL` (Z-up), 68 × 16 × 6.5, 3.4 cm³, sliced: 20 min 54 s, 4.2 g. |
| Features | 2.0 plate (= Part 4 floor) + Ø9 bosses to 6.5 (= Part 4), pilots **Ø4.0 / 4.2 / 4.4 × 6** opening at the bed, 0.5 bridged cap, same as Part 4. **Label = notches in the front edge: 1 = Ø4.0, 2 = Ø4.2, 3 = Ø4.4.** Plus M4 clearance Ø4.5 (Ø11 boss) and M5 clearance Ø5.5 (Ø12 boss), through. |
| Test | Install one Spredsert M3 × 5 per pilot. Pick the pilot where the insert goes in straight with hand force/light tap, does not spin under an M3 screw torqued by hand, and the boss does not split. Check M4/M5 screws pass without force and without visible wobble. Record the chosen Ø in `v4_design_review.md` and set it in the Part 4 build. If the M3-only option is pursued: also pull-test one insert (`proposals/m3_only_fixings.md` §6). |

---

## Print order (all PLA)

Concept E (v4.3E). Procedures, pass criteria and the results table: `print/TEST_SHEET_v4.3E.md`.

1. Plates A/B/C in parallel on H2S No.11–13 (§1.5). If 2026-10-28 printed them, do not reprint: record the results first (O45).
2. Insert coupon → O5 pilot Ø → Spredserts into Part 4.
3. Cradle: lap the boss → assemble Part 4 + load cell (M5 fixed end) + cradle → feeler-gauge 0.35 / 0.40 / 1.0 / ≥ 0.9.
4. T3 gauge rings on the tumbler → `--tumbler-od <D>` (Claude runs the rebuild) → sleeve-only print (≈ 49 min).
5. Live-end M4 screws with the sleeve out → sleeve lock → T4 pull-out (2 L bottle) and insertion → T5 drips.
6. Part 5 fit of the real modules + B8 temperatures at 1 A (E-6). Reprint only the part that failed; prefer short test pieces
   over full 3 h plates.

## Appendix A — v4.2 collet print order (fallback only)

1. Insert test coupon → O5. Groove coupon (H2S) → **H3 flex test** + groove-insert fit.
2. Measure the tumbler OD (T3) → **H1**. Only if H1 and H3 pass: cradle + collar (H2S, one plate) → thread fit and grip on the real tumbler (T4), then the drip test (T5).
3. Part 4 + load cell → 0.35 overload gap, 0.4 lift-off gap, fixed-end stiffness (O4).
4. Diffuser; Part 5 once the HX711 has been measured (O2).
5. Floor tray / grip element / foot: after the §12.2 decision.
