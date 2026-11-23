# Print guide: Ø86 flex-stick iris and v4.2 PLA finger collet (2026-11-04)

**Status:** both designs are sliced for the H2S (Generic PLA, 0.4 nozzle, Textured PEI). Nothing has been printed yet.
The iris is still a proposal: it is not in `docs/PROJECT_STATE.md`, and D2 (+9 mm height) is not accepted.
Reading of the request: "new mechanism" = the Ø86 iris; "original PLA finger design" = the v4.2 collet (12 fingers + collar).

## Which files to print
All times and masses are Orca estimates, from the sliced files.

### Iris (`cad_sw/print/`)
| Order | File | Contains | Time | Filament |
|---|---|---|---:|---:|
| 1 | `SB_iris86_tooth_coupon.gcode.3mf` | 2 thin rings cut from the real crown and cradle | 0 h 53 | 10.4 g |
| 2 | `SB_iris86_crown.gcode.3mf` | Crown | 2 h 05 | 34.7 g |
| 3 | `SB_iris86_cradle.gcode.3mf` | Cradle v5 | 2 h 25 | 43.3 g |
| 4 | `SB_iris86_plate_sticks_bridges.gcode.3mf` | Guide plate, 4 sticks, 4 bridges | 1 h 34 | 39.3 g |
| | **Total without the coupon** | | **6 h 03** | **117 g** |

Each plate fits the 3 h lab slot of 2026-10-28.

### v4.2 finger collet (`mechanical/print/`, unchanged)
Files checked on 2026-11-04. They are newer than the v4.2 STLs (2026-10-19), so no re-slice was needed. The cradle's boss
face z 12.7 lands on a layer top.

| Order | File | Contains | Time | Filament |
|---|---|---|---:|---:|
| 1 | `SB_PLA_H2S-11_groove_coupon.gcode.3mf` | Groove and finger flex coupon | 0 h 19 | 5.1 g |
| 2 | `SB_PLA_H2S-11_cradle_collar.gcode.3mf` | Cradle with 12 fingers + clamp collar | **3 h 48** | 85.1 g |

**The 3 h 48 plate does not fit a 3 h slot.** Ask for a longer slot.
**Update 2026-11-15:** a 3 h-slot variant for one X1C exists: `mechanical/print/SB_PLA_X1C_cradle_collar.gcode.3mf` (2 h 38, 80.0 g; settings and risks in `mechanical/custom_parts_dfm.md` §1.3.1; printed without the coupon, so gate H3 is not met).

**Gates for v4.2 (from `mechanical/custom_parts_dfm.md`):**
- **H1:** finger deflection ≤ 1.0 mm, so the tumbler OD must be about 72 mm or more at contact ID 74. **Measure the tumbler first.**
- **H2:** tighten the collar snug only.
- **H3:** the coupon flex test must pass before the cradle is printed. If the coupon whitens, do not print the PLA cradle.
- **H4:** no hot drinks.
- **Known weak point:** `PROJECT_STATE.md` gives about 52 MPa at full finger travel against 30–40 MPa for PLA. The grip
  element (O39 NBR O-ring) is undecided and not bought.

### Parts both designs need (`mechanical/print/`, X1C)
| File | Time | Filament |
|---|---:|---:|
| `SB_PLA_X1C_part4.gcode.3mf` | 1 h 00 | 26.7 g |
| `SB_PLA_X1C_part5_diffuser.gcode.3mf` | 1 h 49 | 45.6 g |

## Iris orientation and settings
| Part | On the bed | Key settings | Why |
|---|---|---|---|
| Crown | Floor down, tooth tips on the first layer | 0.12 first layer, 0.08 to z 1.0, then 0.2; elephant-foot compensation 0; 100 % infill; brim 4 | Compensation would remove the tooth tips |
| Cradle | Upright, as v4.3E | Tree support to z 16.8 under the floor, 0.08 over the teeth (z 19.92–20.92), 0.10 over the boss face; brim 8; 15 % infill | Same lower body as v4.3E |
| Plate | Tumbler face down | 0.2, 100 % | Smooth top face; bosses and hex recess print upward |
| Sticks | Top edge down, feet up | 0.2, 100 %, brim 6 | Pad bending stays along the layers |
| Bridges | Underside down, foot pockets up | 0.2, 100 % | Pocket walls print clean |

**Mesh check (`print/overhang_check.json`):** all parts are watertight. Flat roofs off the bed, and how they are handled:

| Part | z (mm) | Area (mm²) | What it is | Handled by |
|---|---:|---:|---|---|
| Crown | 0.8 | 54 | Slivers between tooth roots | Valley is about 0.1 wide, closes by itself |
| Crown | 37.8 | 27 | Tops of the 48 flutes | 1.2 mm bridges |
| Cradle | 17.0 | 4 803 | Floor underside, as v4.3E | Tree support |
| Plate | 2.6 | 21 | Counterbore ceiling | Bridge, Ø6.2 |
| Stick | 28.0 | 10 | Ledges where the feet leave the wall | Unsupported, expect slight droop |
| Bridge | 2.5 | 7 | Pin-hole ceiling | Bridge, Ø2.95 |

**Tooth tips in the G-code (`check_tooth_gcode.py`):** all 120 tooth pitches have extrusion on every layer from the first
one. Nothing was dropped.

## What changed in the iris CAD to make it printable
| Change | Before | Now | Reason |
|---|---|---|---|
| Teeth | V tip 0.1 wide, 0.9 high | True radial wedge, 45° draft, 0.75 high, tips about 0.5–0.6 | A 0.1 tip cannot be printed |
| Crown underside | Teeth standing 0.9 proud, floor floating | Floor flush with tips (Y42.25), teeth in a groove R37–41.4 | Floor sits on the bed |
| Cradle v5 | Not modelled | Modelled: floor flat at Y42, face gear, hub Ø16, hex AF13, 3 posts Ø5, M3 pilot Ø2.5 | Mating part did not exist |
| Posts | Plan 270/30/150 | Plan 90/210/330 (in SolidWorks sketch coordinates) | 270 hit the M4 counterbore at R20 |
| Cradle teeth over the R35 M4 counterbore | Solid | Ø8.1 access hole, about 3 teeth lost | Teeth would float over the hole |
| Bridge pocket wall | 0.9 mm | 1.6 mm (`tab_wall` 1.7) | FDM wall rule |
| Bridge trim | R40.6 | R41.0 | Keeps more of the drive wall |

**Locked crown positions:** teeth interlock at 1.5° + 3° k, so the range is 1.5° to 67.5° (stroke 0.09 to 4.05 mm in
0.18 mm steps).

## Verification in CAD
- **SolidWorks interference, 5 states** (crown 1.5°, 34.5°, 67.5° locked; 0° and 70° lifted 1.2 mm), full assembly with cradle:
  the only overlaps are the 4 designed pin press fits, 0.584 mm³ each.
- **Tooth mesh, measured on the STLs (`check_tooth_mesh.py`):**
  - no overlap at 1.5°, 4.5°, 34.5° and 67.5°;
  - 361 mm² overlap at 0° and 3°, which proves the check can fail;
  - flank gap only **0.04 mm**.
- **Flex tests:** crown (`n_teeth`, `h_tooth`, `t_floor`, `r_t0`) and cradle (`n_teeth`, `h_tooth`, `d_hub`, `af_spigot`,
  `r_post`) rebuild with no errors.
- **Sketches:** all sketches I created are fully defined. The 15 imported sketches of the v4.3E cradle history stay
  under-defined (status 2); they were built that way and I left them alone.
- **Floor under the M3 pilot:** 0.6 mm (Y39.0–39.6).

## Tooth coupon: pass criteria
Lay the crown ring on the cradle ring and turn it by hand.
- **Pass:** it drops into mesh every 3° with a clear click, and rides over the teeth under finger force.
- **Too tight (likely, with a 0.04 mm flank gap):** it sits high or will not drop in. Lower `n_k` from 0.95 to 0.90 in
  `build_iris86.py`, rebuild and re-slice.
- **Tips gone or stuck to the bed:** raise `h_tooth` or lower the tooth count before printing the crown.

## Buy or find for the iris
| Item | Qty | Note |
|---|---:|---|
| M3 × 10 **pan head** (ISO 7045) | 1 | **The kit has socket-head M3 only (`procurement`). A socket head does not fit the 2.6 mm counterbore.** |
| M2 × 6 countersunk self-tapping | 8 | Not in the inventory |
| Ø3 × 6 steel dowel | 4 | Not in the inventory. `iris86_pin` is 6.1 mm long; a printed pin is a last resort |
| PTFE tape | 1 | Bearing lines under the sticks and on the bridges |
| M4 screws | 2 | Cradle to Part 4, in hand |

## Iris assembly order
1. Fit the cradle on Part 4 with the 2 × M4. Their heads sit below the floor; **the R35 screw is reached through the Ø8.1 hole.**
2. Put the crown over the hub at the open angle, with the 3 windows over the 3 posts.
3. Press the 4 dowels into the bridges.
4. Stick feet through the plate slots, into the bridge pockets, 8 × M2 from below. Add PTFE tape.
5. Turn the plate unit over and lower it: pins into the outer ends of the cam slots, hex onto the hub, post bosses onto the posts.
6. M3 pan head into the hub (pilot Ø2.5, thread cut directly into PLA, assumed adequate). **Snug only.**
7. **Check:** the crown lifts 1.2 mm and turns freely, and drops into the teeth.

## Not verified
- **Nothing has been printed:** tolerances of the 0.1 mm pockets and plate play, the 0.05 mm pin press fit and the tooth mesh are all untested.
- **Stick strength:** the hand estimate is 16–32 MPa across the layers in the lower wall, which `flex_iris_v5_design.md`
  calls too high for a plain wall. No FEA has been run. **Expect the first failure at the stick root or foot.**
- **Posts and hub:** printed upright, so torque and shear run across the layers. Not calculated.
- **Slicer heights:** the hub shoulder lands at z 24.76 (nominal 24.7), hex top 26.16 (26.2), post top 27.96 (28.0). So the plate
  sits about 0.06 mm high. This is accepted.
- **Water:** the gap under the crown is now 0.25 mm (was 1 mm in the design doc), so drips drain more slowly.
- **Crown teeth bedding:** the first layer of the teeth is the riskiest step of the whole iris, which is why the coupon comes first.
