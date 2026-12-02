# SmartBottle CAD v4.0 / v4.1 / v4.2 / v4.3E — Design Record & Review

**Primary mechanical design record** (replaces `v3_design_review.md`, which is kept as history).
**Current CAD = v4.3E (concept E, built 2026-10-28, §13).** v4.2 (2026-10-19) stays valid as the collet alternative.
§1–8 describe v4.0. **§9 (v4.1) and §11 (v4.2) list every later change and
override §1–8 where they differ.** **§12 (2026-10-26): every printed part is PLA**; it overrides the ABS/ASA and TPU materials in
§2, §4 and §11 (geometry unchanged). **§13 (2026-10-28): concept E** replaces Parts 1/1B/1C/1D with a rigid cup + a PLA sleeve.
Built 2026-10-12 by `mechanical/scripts/build_smartbottle_v4.py` (SolidWorks 2025 via Python; imports the
Builder/assemble code from `build_smartbottle_v3.py`). Record written 2026-10-17 from the script parameters;
the CAD has **not** been rebuilt since 2026-10-12.

Outputs (archived 2026-11-03): `archive/cad/v4.0/SmartBottle_v4.0_*.SLDPRT|SLDASM`, `archive/exports/v4/` (STEP/STL),
`archive/exports/v4/inspection/` (PNG views and sections). Part 2 (diffuser) reuses
`cad_models/SmartBottle_v3.0_Part2_DiffuserRing.SLDPRT` unchanged (still in use by v4.2/v4.3E).

Coordinates: assembly origin = table, **Y up**, all dimensions in mm. Load-cell axis along Z
(fixed end at −Z, live end at +Z).

---

## 1. Assembly stack (assembly Y, mm)

| Item | Y range | Notes |
|---|---|---|
| Part 5 Baseplate | 0 – 14 | Ø86, 1 mm bottom chamfer; batteries/boards in top pockets, Qi coil in underside recess |
| WS2812B 24-LED ring (OD 86 / ID 71) | 14 – 16.8 | sits on Part 5 |
| Part 2 Diffuser (v3 file) | 16.8 – 19.8 | Ø86 / Ø72, 1.5 × 45° TIR prism on the outer top edge |
| Part 4 Mid-chassis | 14 – 38 | Ø70 spigot passes through ring and diffuser; Ø79 body rests on the diffuser |
| Load cell VLT-LCS002 | 22 – 34.7 | 80 × 12.7 × 12.7, through the Part 4 wall at both ends |
| Part 1 Cradle | 22 – 72 | skirt 22–42, floor 39–42 (tumbler floor Y 42), threaded band 42–52, fingers 52–72 |
| Part 1D TPU floor tray (v4.2) | 42 – 47 | 1 mm floor + 5 mm rim; tumbler stands at Y 43 |
| Part 1C TPU grip ring (v4.2) | 67.2 – 70.2 | in the finger-tip groove (Y 67.2–71.0); v4.0/v4.1 had a 30 mm slotted liner here |
| Part 1B Clamp collar | 48 – 78.5 (open) / 42 – 72.5 (clamped) | modelled at first contact; 2 turns (6 mm) to the shoulder stop |

Overall: Ø86 × 72 mm to the finger tips; 78.5 mm to the collar top when open.

## 2. Parts, materials, process

| Part | Material | Key features |
|---|---|---|
| 1 Cradle | ABS/ASA | 12 fingers 1.8 thick × 20 long (bore Ø76, OD Ø79.6), 12 slits 1.6 wide; male RH thread P3 on Ø80 root, 10 mm band; 2 bayonet keys (2 × 3 × 4) at Y 27–31; live-end boss with 2 × M4 clearance + Ø8 counterbores from the tumbler floor; skirt relief channels for the load-cell ends; 14 grip flutes |
| 1B Clamp collar | ABS/ASA | Ø86 OD, 20° internal cone, female RH thread P3 (~0.45 mm flank clearance), 1.6 mm lead-in counterbore, 18 grip flutes, 1.7 mm wall at the thread |
| 1C Grip ring (v4.2) | TPU | ID 74.0 / OD 77.2 × 3.0, 0.3 inner chamfers; seats in the 0.6 mm finger-tip groove |
| 1D Floor tray (v4.2) | TPU | OD 75.8, 1.0 floor and wall, 5.0 tall; covers the M4 heads |
| 2 Diffuser | PLA, natural/translucent (assumed; PETG unavailable) | unchanged v3 part |
| 4 Mid-chassis | PLA | 3 mm wall (R36.5–39.5), 2 mm floor; fixed-end pedestal with one M5 clearance hole + Ø10 × 5 counterbore from below; overload stop under the live end; fixed-end wall window 13.2 × 7.5; live-end U-notch; L-shaped bayonet keyways; 4 insert bosses Ø9 with Ø4.2 × 6 pilots; IMU boss + 2 Ø2 pins; ESP32 pocket 18.5 × 23 × 1; wire holes; LED-ring wire notch |
| 5 Baseplate | PLA | *(as built in v4.1/v4.2, used unchanged by v4.3E)* TW102050 pocket 56 × 22 × 10.5 (centred); TP4056 pocket 18.5 × 28.5 × 6.2 to the +Z wall (under the live end); HX711 pocket 36 × 23 × 4 on −Z; ERM pocket **removed in v4.1**; tactile-switch pocket 8 × 8 × 11.2 (**too small for the kit 12 × 12 switch, O37**); underside: Qi recess Ø49 × 1.5, non-slip groove (R38–40.5 × 1.2), 4 × M3 clearance + Ø6.5 × 3.2 head recesses at (±21.6, ±20.9), PCD Ø60.1; USB-C window 9.5 × 4 (+Z), button port Ø7.2 (+X) |

## 3. Load path and clearances (the weighing junction)

Everything above the load cell's live end floats. The only allowed contacts are the M4 screws into the live
end and, under overload, the stops.

| Gap | Value | Purpose |
|---|---|---|
| Live end ↔ Part 4 overload stop | **0.35** (down) | protects the cell under a hard push |
| Cradle floor underside ↔ Part 4 rim | 1.0 (down) | secondary; must stay > 0.35 |
| Skirt ↔ Part 4 OD | 1.0 radial | no shunt under side load |
| Skirt bottom ↔ diffuser top | 2.2 | no shunt |
| Bayonet key ↔ keyway leg | 1.0 up / 1.0 down, ~1.0 tangential at lock | lift-off stop and anti-rotation (see N1) |
| Load-cell fixed end ↔ cradle relief channel | ≈1.0 radial at the bar corners (derived) | fixed end must not touch the floating skirt |

The load-cell wires leave from the fixed end, so no wire crosses the weighing junction (Part 1 is passive).

## 4. Grip mechanism (collet)

Assumptions: fingers treated as straight cantilevers fixed at the threaded band, tip load from the cone.
- Collar travel 6 mm × tan 20° = **2.2 mm radial** per finger tip. **v4.2:** the grip ring (ID Ø74) touches the tumbler
  ≈2 mm below the tip, where the finger closes 1.85 mm → ≈Ø70.3 (rigid ring), ≈Ø69.7 with TPU squeeze *(assumed)*.
  Target tumblers Ø70–73 (unmeasured). Details: `proposals/tpu_liner_redesign.md` §4.
- Slits do not close: circumference loss 2π × 2.2 = 13.8 mm < 12 × 1.6 = 19.2 mm of slit width.
- Peak bending strain at the slit root at full travel: ε = 3tδ / (2L²) = 3 × 1.8 × 2.2 / (2 × 20²) ≈ **1.5 %**.
  The ABS/ASA design limit used in the 2026-10-12 decision is ~2 % (assumed, not from a datasheet).
  Curved fingers are stiffer than this model; the first print pair settles it.
- Finger thickness 1.8 mm meets the 1.6 mm FDM rule but is below the ≥2 mm target set on 2026-10-12.

## 5. Fasteners

| Joint | Fastener | Notes |
|---|---|---|
| Load-cell fixed end → Part 4 | **M5 × 10** × 1, from below | inner M5 hole only; outer hole sits over the wall window (O4). Max length ≈18 mm, or the tip reaches the cradle floor (shunt). |
| Cradle → load-cell live end | **M4 × 10** × 2, from the tumbler floor | heads in Ø7.9 × 4.2 counterbores under the TPU floor tray (the counterbores were missing in v4.0/v4.1, see §11). Fit the screws before the tray and ring. Max length ≈15 mm, or the tip passes the cell underside and bridges the 0.35 mm overload gap. |
| Part 5 → Part 4 | M3 × 16 × 4, from below | into AMTEC Spredsert M3 × 5 press-in inserts; pilot Ø4.2 × 6 not yet verified (O5) |

## 6. Status of the v3 review items (v3_design_review.md §4)

| v3 item | v4 status |
|---|---|
| 1 Collet does not grip | **Resolved in CAD:** adjustable cone, 2.2 mm radial travel + TPU liner. Verify on print. |
| 2 Fingers 1.1 mm | **Improved** to 1.8 mm (target ≥2 mm not reached). |
| 3 No lift-off stop | **Added** bayonet keys — but see N1. |
| 4 Load-cell geometry unverified | Real 80 mm cell modelled from the listing; **measure on arrival**. |
| 5 Battery mismatch | **Resolved:** Part 5 grown to 14 mm for TW102050. |
| 6 Qi coil under LiPo | **Deferred to Tier 2 (2026-11-03):** Tier 0 charges from USB-C only, so the coil is not fitted. Still open for Tier 2: 2.0 mm of PLA between the coil recess and the battery pocket; ferrite backing must be confirmed. |
| 7 Condensation path | **v4.2:** the ring diverts run-down water out through the finger slits; the floor tray catches the rest; O17 drip edge on the skirt. Not tested (T5). |
| 8 HX711 seat | **Resolved in CAD:** Part 5 pocket on −Z (proposed to close O2 after measuring). |
| 9 ERM in static base | **Open (O3):** pocket kept in Part 5. |
| 10 Keys can shunt load | Clearance ~1 mm; acceptable. |

## 7. New review findings (2026-10-17)

- **N1 — Lift-off stop gap too large (decide).** The keys catch after **1.0 mm** upward travel, while the
  down stop is 0.35 mm. The cell reaches its overload strain long before 1.0 mm, so the stop does not protect
  the cell in tension (e.g. tumbler pulled while the base is held). Proposal: reduce the upward key gap to
  ≈0.35–0.5 mm after measuring the printed keyway tolerance.
- **N2 — Thin sections in Part 5 / cradle:** M3 hole ↔ HX711 pocket wall ≈1.2 mm; switch-pocket floor over the
  non-slip groove 0.8 mm; skirt wall at the relief channels 1.5 mm. All below the 1.6 mm rule; fix in the next rebuild.
- **N3 — Screw-length limits** (§5) must be printed on the BOM/assembly instructions.
- **N4 — Presentation slides are v2-era** (see `STATUS.md`); only `exports/v4/inspection/` showed v4 (now `archive/exports/v4/inspection/`).

## 8. Open items

O1 Qi RX PCB pocket · O2 HX711 seat (CAD done, measure) · O4 single M5 stiffness · O5 insert hole size ·
N1 lift-off gap · N2 thin sections · ESP32 header height (~12 mm vs 24 mm free) · ERM keep/drop (O3) ·
print a cradle + collar + liner pair first to tune thread clearance and grip.

---

## 9. v4.1 revision (built 2026-10-17)

Script: `scripts/build_smartbottle_v4_1.py` (parameters at the top; imports the v4/v3 builders; v4.0 files untouched).
Outputs (archived 2026-11-03): `archive/cad/v4.1/SmartBottle_v4.1_*` (the v4.1 cradle stays in `cad_models/`: the v4.2 `m4check`
step opens it), `archive/exports/v4.1/` (STEP/STL, `build_log.txt`), `archive/exports/v4.1/inspection/` (20 PNGs: assembly iso/front/top, SectionXY/YZ, per part).
Part 1B, 1C geometry identical to v4.0 (rebuilt under the v4.1 name); Part 2 still the v3.0 file.

### 9.1 Changes

| # | Item | v4.0 | v4.1 | Part |
|---|---|---|---|---|
| N1 | Bayonet keyway leg (assembly Y) | 26.0–32.0 → 1.0 up / 1.0 down | **26.0–31.4 → 0.4 up** / 1.0 down | 4 |
| ERM | ERM pocket Ø10.2 × 2.8 + wire channel (−33, 2..13) | present | **removed**; ERM not in assembly. No LDR window existed. | 5 |
| N2a | M3 screws Part 5 → Part 4, model (X, Z) | (±20.9, ±20.9), PCD 59.1 | **(±21.6, ±20.9)**, PCD 60.1 (Part 4 bosses follow) | 4, 5 |
| N2b | Tactile-switch pocket depth | 12.0 | **11.2** (floor Y 2.8; port Ø7.2 at Y 7 starts at Y 3.4) | 5 |
| N2c | Skirt relief channels (outer radius) | R41.5 | **R41.4** | 1 |
| N2c | Skirt grip-flute centres (Ø2) | R43.0 | **R43.4** | 1 |
| N2d | Part 4 flange underside | 4.5 mm flat ledge R35→39.5 | **1.8 mm land R35→36.8 + 45° chamfer to R39.5 at local Y 8.5**; 0.8 mm land still clamps the diffuser (bore R36) | 4 |
| O2 | HX711 pocket | 36 × 23 × 4, −Z, centre Z −24.5 | unchanged — `assumed` until the module is measured | 5 |
| O17 | Drip edge | none | **45° × 1.5 inner bevel on the skirt bottom**; the outer 1.0 mm land (R42–43, Y 22) is the lowest edge | 1 |

**O17 rationale.** Condensate that runs down the outside of the collar/skirt reaches the skirt bottom. With a square
edge it can wick inward across the bottom face into the 1.0 mm skirt gap and onto Part 4. With the bevel it would have
to climb a 45° face to get inward, so it drips off the outer land at R42–43. That is outside Part 4 (R39.5), onto the
diffuser's sloped TIR prism (R41.5–43), which sheds it outward. Contained change (one revolve profile). It does not
seal anything: water on the table still reaches the LED-ring edge. Not tested.

**O2 placement check.** Pocket X ±18, Z −36…−13, Y 10–14. Fixed-end M5 at Z −20, so the HX711 sits within ≈20 mm of
the cell's cable exit (≤ 50 mm). It overlaps the Qi coil footprint (R ≤ 24.5) only at its inner edge, 8.5 mm above
the coil recess. It is the farthest −Z position that keeps ≥ 2.8 mm to the Ø86 wall at the corners.

### 9.2 Gaps measured in the v4.1 assembly (B-rep face probe, `measure` step, see build_log.txt)

| Gap | Upper Y | Lower Y | Measured | Design |
|---|---|---|---|---|
| Overload stop (down): load-cell underside – Part 4 stop | 22.000 | 21.650 | **0.350** | 0.35 |
| Lift-off stop (up): keyway leg ceiling – key top | 31.400 | 31.000 | **0.400** | 0.40 |
| Key bottom – keyway leg floor | 27.000 | 26.000 | 1.000 | 1.0 (> 0.35, so keys never take load in compression) |
| Cradle floor underside – Part 4 rim | 39.000 | 38.000 | 1.000 | 1.0 |

**Interference check: 0 interferences** (TreatCoincidenceAsInterference = off). This held both at assembly build and
on re-run against the saved file. The ~0.2 mm thread-flank rub recorded for v4.0 did not appear, although the thread
geometry is identical. The 2026-10-12 log was not saved, so that difference cannot be traced.

**Assumptions / limits of the stops.** The gaps are static and unloaded. With the tumbler in place, the live end
sinks by the cell's deflection δ, so the down gap → 0.35 − δ and the up gap → 0.4 + δ. δ at 1 kg is **unknown**
(measure with a dial gauge on arrival). Common practice is a stop that engages at ≈120–150 % of rated load
`[assumed rule of thumb, not from a standard]`, so both gaps may need retuning to the measured δ. FDM tolerance on a
0.4 mm feature is of the same order (≈ ±0.1–0.2, assumed). Measure both gaps on the print with feeler gauges and
sand or shim to 0.35 / 0.4 ± 0.05.

### 9.3 Wall sections after v4.1 (FDM rule ≥ 1.6)

| Location | v4.0 | v4.1 |
|---|---|---|
| M3 hole ↔ HX711 pocket (Part 5) | 1.2 | **1.9** (21.6 − 1.7 − 18.0) |
| Switch-pocket floor over the non-slip groove (Part 5) | 0.8 | **1.6** (2.8 − 1.2) |
| Skirt at the relief channels (Part 1) | 1.5 | **1.6** (43.0 − 41.4) |
| Skirt at the grip flutes (Part 1; not flagged in v4.0, same issue) | 1.5 | **1.9** (42.4 − 40.5) |
| Part 4 flange overhang | 4.5 flat | **1.8 flat + 45°** |
| M3 head recess ↔ Qi recess, horizontal (Part 5 underside) | 1.8 | 2.3 |
| Insert boss (Ø9) ↔ spigot OD, Part 4 | merged | merged (boss edge R34.56 inside the solid R33–35 spigot wall) |

**Cost of N2c:** the load-cell bar corners (R40.5) now clear the relief channel by **0.9** radial (was 1.0). That is
still more than the 0.35 down stop, but it is now slightly less than the 1.0 skirt-to-Part 4 gap. Under a side load
the skirt would touch a fixed-end corner first. Either contact is a shunt, so the margin is unchanged in kind.
The flute depth is now 0.6 mm (cosmetic grip only).

**Still below target (accepted, unchanged):** fingers 1.8 (target ≥ 2), collar wall at the thread 1.7, TPU liner 1.0
(compliant part), Qi recess ↔ battery pocket 2.0 (ferrite backing unconfirmed). New in v4.1: the cradle's first
layer is a **1.0 mm wide ring** (drip land), so it needs a brim (see `custom_parts_dfm.md`).

### 9.4 Review status after v4.1

N1 **closed in CAD** (verify on print) · N2 **closed in CAD** · ERM/LDR **removed** · O17 **done in CAD** ·
O2 pocket kept, `assumed` · N3 (screw-length limits) and N4 (old slides) still open · O1, O4, O5 unchanged.

## 10. Print aids and print preparation (2026-10-19)

Script: `scripts/build_print_aids_v4_1.py` (steps `coupon`, `footring`, `part2`). Both new parts are modelled on the
Front plane, so their STEP/STL are **Z-up** (bed face at Z 0). Exports in `archive/exports/v4.1/` (archived 2026-11-03), all watertight
(trimesh). Print settings: `custom_parts_dfm.md`.

| Part | Geometry | Purpose |
|---|---|---|
| `SmartBottle_v4.1_TestCoupon_Inserts` (PLA) | 68 × 16 plate 2.0 + Part 4-style Ø9 bosses to 6.5; pilots Ø4.0/4.2/4.4 × 6 from the bed (notch labels 1/2/3); M4 Ø4.5 and M5 Ø5.5 through holes | O5: choose the Spredsert pilot; check clearance-hole sizing. Tessellated holes are within 0.02 of nominal. |
| `SmartBottle_v4.1_Part5F_FootRing` (TPU) | R38.15–40.35 × 1.6 in the R38–40.5 × 1.2 groove: 0.15 radial clearance per side, 0.4 proud *(assumed values)* | Non-slip foot |
| `SmartBottle_v3.0_Part2_DiffuserRing` | unchanged, re-exported into `exports/v4.1/` | Complete the v4.1 print set |

STL review findings (2026-10-19, orchestrator trimesh pass) and their print-side fixes, all in `custom_parts_dfm.md`:
SolidWorks STLs are Y-up (rotate per part); Part 4 overload-stop face at 7.65 and cradle boss underside at 12.70 are
off the 0.2 layer grid → height-range modifiers; cradle boss face lapped flat after printing; cradle supports are
tree(auto), build-plate-only (verified under the boss in the G-code; the bayonet keys are at z 5.0, not 14.0); cradle bed contact 258 mm² → 8 mm brim. No CAD change was needed. Sliced projects: `mechanical/print/` (`scripts/build_print_projects.py`).

## 11. v4.2 revision — TPU grip ring + floor tray (built 2026-10-19)

Decision: PROJECT_STATE 2026-10-19 (O30). The slotted 30 mm liner (12 free-standing 20 × 1 mm flaps, about 3,000 retractions)
was judged unprintable. Proposal and calculations: `proposals/tpu_liner_redesign.md` (approved → implemented).
Script: `scripts/build_smartbottle_v4_2.py`. It imports v4.1, v4 and the print-aid builders; the v4.1 files are untouched.
Outputs: `cad_models/SmartBottle_v4.2_*`, `exports/v4.2/` (STEP/STL, `build_log.txt`) and `exports/v4.2/inspection/` (32 PNGs).
Part 5, Part 4, 1B and the insert coupon have the same geometry as v4.1 and were rebuilt under the v4.2 name. **O32 (user, 2026-10-19):**
the Part 5F foot ring is now a grip fit: R37.95–40.35 × 1.6 (ID 0.1 undersize on the R38 groove wall, OD 0.15 radial clearance, 0.4 proud;
`FOOT_RING_GRIP` = 0.05). It is a stand-alone part, so it is not in the assembly interference check.

### 11.1 Changes

| # | Item | v4.1 | v4.2 | Part |
|---|---|---|---|---|
| CR-1 | Grip-ring groove in the finger bore | none | root R38.6 (0.6 deep), Y 67.2–71.0: flat ledge at 67.2, 3.2 straight root, 0.6 × 45° top flank, 1.0 tip land. Made with 4 extra points in the base revolve. | 1 |
| CR-2 | Part 1C | slotted liner Ø76 × 30 × 1 | **grip ring** ID 74.0 / OD 77.2 (`RING_OD`, a single parameter) × 3.0 | 1C |
| CR-3 | Part 1D | — | **floor tray** OD 75.8, floor 1.0, rim 1.0 × 5.0 | 1D |
| CR-4 | Assembly | liner at Y 42 | tray at Y 42.0, ring at Y 67.2 | asm |
| CBORE | M4 head counterbores | **missing**: the extrude-cut went UP (Y 42–46.2), so the heads would have stood 4 mm proud of the floor | Ø7.9 × 4.2 **down** (Y 37.8–42.0), made as a revolve cut about each screw axis and volume-checked (144.3 mm³ each). Ø7.9 instead of Ø8 because Ø8 is tangent to the boss end face at Z 39, which made the revolve fail. | 1 |
| O31 | M4 head passage | the Ø7.0 head at Z 35 reaches R38.5, past the R38 bore → **cannot be installed** | vertical scallop R3.75 (0.25 head clearance) around the Z 35 screw axis, from the tip to Y 42. Maximum 0.75 deep into the bore: finger 1.05, band 1.25 locally. The Z 20 screw (head to R23.5) is clear. | 1 |

**How the counterbore bug was found:** STL sections of the v4.1 cradle at Y 40–41.9 show only the Ø4.5 clearance hole, and
at Y 42.5–46.2 they show the Ø8 circle cut into the band wall. FeatureCut4 on that plane cut upward for both `Dir` values
(16.0 mm³ removed either way; build_log 2026-10-19 13:15).

### 11.2 Verification (build_log.txt, 2026-10-19)

| Check | Result |
|---|---|
| Interference, master assembly (at build and re-run on the saved file) | **0 interferences** |
| Overload stop (down), cell underside to Part 4 stop | **0.350** (design 0.35) OK |
| Lift-off stop (up), leg ceiling to key top | **0.400** (design 0.40) OK |
| Key bottom to leg floor | **1.000** OK |
| Cradle floor underside to Part 4 rim | **1.000** OK |
| Ring | ledge Y 67.2, ring top Y 70.2, 0.2 axial clearance to the flank; protrudes 1.0 beyond the Ø76 bore; OD line-to-line with the groove root (0.00) |
| Tray | 0.10 radial clearance in the bore; tumbler at Y 43.0 |
| O31 head check: Ø7 × 4 head envelopes (travel Y 42–80 and seat Y 37.8–41.8, per screw) against the cradle | **v4.1: 3 interferences** (both seats 90.3 mm³ each, because there was no counterbore; Z 35 passage 32.9 mm³) · **v4.2: 0** |
| Groove coupon slice (H2S, ASA) | groove heights fall on layer tops; no support |
| Cradle print frame | boss face still at z 12.70 (318 mm² down-facing), so the 12.4–13.0 @0.10 modifier stays; groove at z 45.2–49.0 |

### 11.3 Wall sections below 1.6 (accepted, stress-justified)
Finger at the groove 1.2 (bending stress ≈0.5 of the root stress, because the moment at 4.6 mm from the tip load is small) ·
finger at the O31 scallop 1.05 over a 4.7 mm wide strip mid-finger · band at the scallop 1.25 to the thread root ·
ring 1.6 and tray 1.0 (TPU, not structural). Unchanged: fingers 1.8, collar thread wall 1.7.

### 11.4 Open after v4.2
T1–T5 in the proposal: ring OD choice (77.0 / 77.2 / 77.4), grip on the real tumbler, collar effort, drip path. The tumbler OD and the
load-cell M4 hole positions (Z 20 / 35, from the listing) are still unmeasured. If the real hole is further out, enlarge `R_M4_PASSAGE`.


## 12. 2026-10-26 all-PLA decision

**User decision (via the orchestrator):** every printed part is PLA. No ASA (H2S No.14) and no TPU (X1C No.01–02).
**No CAD geometry changed; the v4.2 assembly (0 interferences, gaps 0.350 / 0.400 / 1.000 / 1.000) still stands.**
Print data: `custom_parts_dfm.md`. M3-only fixings study (the M4/M5 screws are not in hand): `proposals/m3_only_fixings.md`.

### 12.1 Cradle + collar in PLA: the former fallback conditions are now hard constraints
The 2026-10-22 PLA-fallback analysis applies unchanged, but its conditions are now **design constraints** (`custom_parts_dfm.md`
"PLA cradle + collar — HARD CONSTRAINTS"):
- **H1** finger deflection at the tumbler contact at snug ≤ 1.0 mm (aim ≤ 0.8). With contact ID 74, **tumbler OD ≳ 72 mm** (T3).
  The finger root is ≈ 52 MPa at full collar travel vs ≈ 30–40 MPa assumed PLA interlayer strength. Refinement: with the load at
  the groove contact (a = 17.9, not L = 20), δ_c = 1.0 gives ≈ 30 MPa (the 2026-10-22 table said 24), so the margin is thin.
- **H2** collar snug only, never to the shoulder stop. **H3** the T2-PLA finger flex test passes (no whitening). **H4** PLA use limits
  (Tg ≈ 55–60 °C assumed, creep → re-tighten, brittle on drops).
- §4's ABS/ASA strain limit (~2 %) no longer applies. The finger is now governed by H1.

### 12.2 Former TPU parts: PLA-only / COTS replacement proposal (decision needed, no CAD rebuilt)
Minimal changes to v4.2 only (the orchestrator is studying alternative cradle concepts separately). COTS non-printed elastomers are
allowed but **must be purchased**.

| Part | Function lost without TPU | Options considered | **Proposal** |
|---|---|---|---|
| **1C grip ring** | compliance (squeeze), friction on the tumbler, foldable for install | (a) **Bare PLA fingers:** contact Ø76 → a Ø72 tumbler needs 2.0 of deflection → ≈ 47 MPa at the root, which violates H1; PLA on steel has low friction ✗. (b) **Rigid PLA ring:** a closed ring blocks the fingers (the circumference must shrink 2π × 1.85 = 11.6); it would need splitting into 12 segments = integral PLA lands (CAD), rigid, low μ (PLA/steel ≈ 0.2–0.3, assumed) — second choice. (c) **PLA flexure pads:** thin free-standing PLA tabs bring back the printability problem of the rejected liner flaps plus interlayer fatigue ✗. (d) **COTS O-ring in the existing groove** | **(d) NBR-70 (or silicone) O-ring in the unchanged CR-1 groove** (root Ø77.2, 3.2 axial). Contact ID ≈ 77.2 − 2·CS: **CS 1.5 → ≈ 74.2** (≈ the v4.2 ring), **CS 2.0 → ≈ 73.2**, **CS 2.5 → ≈ 72.2**. Choose CS from T3 so that (ID_c − D)/2 + squeeze ≤ 0.8–1.0 (H1) and ID_c ≥ D + 0.2 (insertion). For D = 72: CS 2.0. O-ring ID ≈ 77.2 − 2·CS + 0.5…1.0, so its OD is ≈ 1 % compressed into the groove root and it stays seated. Rubber gives the squeeze and friction back (μ ≈ 0.5+, assumed). It folds through the Ø76 tip like the TPU ring. **No CAD change.** Fallback: Ø2 NBR O-ring cord cut to length and CA-spliced. |
| **1D floor tray** | cushioning; (it never sealed: 0.1 radial gap) | PLA tray from the same STL; PLA tray + adhesive felt/silicone dots; no tray | **PLA tray, same STL, no CAD change.** It still covers the M4 heads and catches drips. Both parts are PLA, so the 0.1 radial clearance in the Ø76 bore is kept (similar shrink). ≈ 6.8 g. Walls 1.0 (non-structural, below the 1.6 rule): Arachne, 100 %. Steel tumbler on PLA is acceptable. Add felt dots only if it rattles; they raise the tumbler ≈ 1 mm relative to the grip groove. |
| **5F foot ring** | friction on the table, no scratching, compliance | PLA ring (slides, scratches ✗); **COTS O-ring/cord in the existing groove**; self-adhesive rubber feet | **O-ring CS 2.0 in the existing groove** (R38–40.5 × 1.2, i.e. Ø76/Ø81), ID ≈ 74–75, stretched 1.3–2.7 % onto the Ø76 inner wall (retention as O32), **≈ 0.8 proud**. Fallback: 4 self-adhesive rubber/silicone feet Ø8–10 × ≤ 1.5 at 0/90/180/270°, centred at R ≈ 31: this clears the Qi recess (R ≤ 24.5), the M3 head recesses (≈ 44°, R 30) and the groove. Keep the feet ≤ ≈ 1 mm proud so the Qi coupling distance does not grow (check charging on the bench). |
| **TPU test plate** (T1) | ring OD choice | — | **Dropped.** Replaced by O-ring fit trials in the PLA groove coupon (T2-PLA) and in a printed Part 5 groove. |

**Purchase if approved** (sizes are proposals; buy 2 IDs per section): O-rings NBR-70, CS 1.5 / 2.0 / 2.5, IDs ≈ 72.5–75 (grip,
3–6 pcs) and CS 2.0, ID ≈ 74–75 (foot, 2 pcs). Optional: 4 self-adhesive rubber feet ≤ 1.5 thick.
With these, the PLA print set grows only by the floor tray (same STL). `build_print_projects.py` gets a `SB_PLA_X1C_floor_tray`
project once the tray is approved.

### 12.3 Print projects (rebuilt 2026-10-26)
- Primary set in `print/`: insert coupon, PLA groove coupon (T2-PLA), PLA cradle + collar (H2S No.11–13), Part 4, Part 5 +
  diffuser. ASA and TPU projects moved to `archive/print/`. Times and checks: `custom_parts_dfm.md` §1.3.
- **Bug found and fixed:** the 12.4–13.0 @0.10 layer range of the 10-19 (ASA) and 10-22 (PLA) cradle projects sat on the
  **collar**, so the cradle boss face (z 12.70) would have printed at 12.6/12.8, and the old plate-level Z check could not see it.
  With the range on the cradle, Orca refuses organic tree support ("Variable layer height is not supported with Organic supports"),
  so the cradle now uses `support_style = tree_strong`. The G-code is verified per object: cradle layers 12.5/12.6/12.7/12.8/12.9,
  support interface to 12.5, support top 16.8. Plate time 3 h 48 min, 85.1 g PLA.


## 13. v4.3E: concept E, a rigid cup + a tumbler-specific PLA sleeve (built 2026-10-28)

**Trigger:** the user chose concept E (O41 cradle options, orchestrator brief 2026-10-28), to be printed the same day on 3 × H2S.
Script: `scripts/build_smartbottle_v4_3E.py`. It imports v4.2 / v4.1 / v4 / v3, and none of those files changed. Print plates:
`scripts/build_print_projects_v4_3E.py`, which imports `build_print_projects.py` (unchanged). Outputs: `cad_models/SmartBottle_v4.3E_*`,
`exports/v4.3E/` (STEP/STL, `build_log.txt`, `inspection/` PNGs). **Part 4, Part 5 and the diffuser are the v4.2 files, unchanged.**
Concept E replaces the 12 collet fingers, the threaded collar (1B) and the grip ring (1C). The sleeve floor takes over the floor-tray
role (1D), so 1B, 1C and 1D are not used. The v4.2 collet set stays valid as the alternative.

### 13.1 Assumptions
- Tumbler OD **unknown** (T3 not done). Default build value **D = 72.0** *(assumed)*. The fixed cup bore limits the range to
  D 70.0–74.6. The tumbler wall is taken as rigid, which gives an upper bound on the grip force.
- PLA (printed): E ≈ 3.5 GPa, in-layer tensile strength ≈ 50 MPa, compressive yield ≈ 60 MPa *(all assumed, generic values)*.
  PLA on stainless steel μ ≈ 0.2–0.3 *(assumed, brief)*.
- Load-cell live-end hole positions Z 20 / 35 are still the listing values *(assumed, B0 not measured)*.

### 13.2 Geometry (assembly Y, mm)

| Item | v4.2 | v4.3E |
|---|---|---|
| Skirt, drip land (O17), bayonet keys Y 27–31, relief channels, flutes, live-end boss face **Y 34.7 (print z 12.70)**, Ø4.5 holes, Ø7.9 × 4.2 counterbores | — | **unchanged** (the relief channels and flutes are now cut upward from the skirt bottom plane, so the cut direction cannot flip; the removed volumes match v4.2) |
| Above the floor (Y 42) | threaded band + 12 fingers 1.8 × 20, bore Ø76, collar Ø86 up to Y 78.5 | **rigid cup**: bore **Ø79.0**, wall **3.5** (OD 86 = the old collar envelope), rim at **Y 72.0** (= v4.2 finger tips; max height 72.0 vs 72.5–78.5 in v4.2). Rim chamfers 0.8 inside, 0.6 outside |
| O31 head scallop | R3.75 at Z 35 | **not needed**: the M4 head (Ø7.0) at Z 35 reaches R38.5 and the bore is R39.5 (1.0 clear) |
| Sleeve lock | — | 2 bayonet **L-slots** at 0° / 180°. Entry slot at +20° (rim → Y 45.4); pocket R39.5–40.7 over −6.4…+26.4°, Y 42.0–45.4, with a flat ceiling (1.2 overhang, print z 23.4). Wall behind the slot 2.3 |
| Thumb notches | — | 2 × half-disc R8 at the rim at ±Z (90° / 270°), to pinch the sleeve for removal |
| **Sleeve (new, Part 1S)** `Sleeve_D<od>` | — | Floor 1.2 on the cup floor (the tumbler stands at Y 43.2); height 29.8 (top at Y 71.8, 0.2 below the rim). Ring wall **1.6** around a bore of **D + 0.6**. **8 ribs** (at 22.5° + 45° i), section 2.0 → 1.0 chord, crest **D − 0.5** (radial interference **0.25**). Crest length **8.0** at local Y 18.3–26.3 (17.1–25.1 above the tumbler base), **lead-in 3.5 (9.8° from vertical)** at the top, 45° bottom end. **8 pads** (at 45° i, 3.0 wide) out to R39.3 = **0.2 radial slip clearance** in the cup. **2 lugs** at the bottom (8.0 wide × 3.0 high, out to R40.4): 0.3 radial and 0.5 tangential clearance in the pocket, **0.4 axial play** |
| **Gauge rings (new)** `Gauge_D700…D740` | — | Same section (no floor, no lugs), **6.0 tall**, crest 1.85 long; D = 70.0 … 74.0 in 0.5 steps. **Size code = notches in the top edge at the pads: 0 notches = D70.0 … 8 notches = D74.0** |

All sleeve radii follow D (`radii()` in the script): bore D/2 + 0.3, crest D/2 − 0.25, ring outer D/2 + 1.9, and the pads always
reach R39.3. At D = 74.6 the pads have zero height, so the script refuses a larger D.

### 13.3 Function and load path
- **Weighing:** tumbler → ribs → sleeve → sleeve floor → cup floor → boss → live end. The sleeve sits only inside the floating
  cradle, and above Y 42 nothing else comes near the cup (Ø86 = the old collar envelope). The skirt is unchanged, so every v4.2 shunt
  clearance is unchanged (skirt ↔ Part 4 1.0, relief ↔ cell corner 0.9).
- **Lifting the base with the tumbler** still works: tumbler → rib friction → sleeve → lugs → pocket ceiling (after 0.4 of play) →
  cradle → bayonet keys → Part 4 (after the 0.4 lift-off gap). This needs the sleeve to be locked, which is why it has a twist lock
  rather than a plain slip fit.
- **Anti-rotation:** in the locked position the lug sits against the end of the pocket in the CCW direction (seen from above).
  To lock: push the sleeve down in the entry slot and turn it **CCW ≈ 20°**. To remove: turn it **CW** and lift with the thumbs in
  the notches. A CCW ("unscrew") twist of the tumbler presses the lug onto its stop. A CW twist can unlock the sleeve, because there
  is **no detent** (open item E-3).
- **Drips (R1):** fluid touches only the tumbler. Drips run down the 0.3 gaps between the ribs into the **sleeve floor** (the old tray
  role; lift the sleeve out to empty it). Overflow over the cup rim runs down the outside of the cup to the O17 drip land, outside
  Part 4. Remaining path: water that gets between the sleeve and the cup reaches the cup floor and can follow the live-end screws
  through the Ø4.5 holes (the v4.2 tray had the same path). If T5 shows this, put a dab of silicone on the screw heads.
- **Assembly order:** Part 5/4 + load cell as in v4.2 → cradle bayonet (−12° in, +12° to lock) → **live-end screws from the cup floor
  with the sleeve out** → sleeve (lugs into the slots, push, turn CCW) → tumbler. The hex key goes straight down the Ø79 bore:
  30 mm from the rim to the floor plus the 4.2 counterbore, so use a key arm ≥ 40 mm long (3 mm hex for M4 ISO 4762).
- **M3 compatibility (history: M4/M5 are in hand and used since 2026-11-03, O40 closed):** the cradle side takes an M3 without changes. The Ø4.5 hole clears it, and the Ø7.9 × 4.2
  counterbore holds an M3 SHCS (dk 5.5, k 3.0) on an ISO 7089 Ø7 × 0.5 washer: the stack is 3.5, so the head sits 0.7 below the floor
  and the sleeve still sits flat. The washer is mandatory (`proposals/m3_only_fixings.md` §5). Location is then only ±0.5 radial
  (washer in the counterbore, M3 in Ø4.5). That uses up half of the 0.9–1.0 skirt clearances, so centre the cradle before tightening
  and feeler-gauge it (O9). **However, an M3 at the live end needs a nut under the cell, i.e. the Part 4 pad notch + nut access from
  the study, and that is not in Part 4 v4.2.** With today's Part 4 the live end needs the M4 screws. Concept E has no collar torque,
  which removes the largest load on a single-screw joint.

### 13.4 Grip estimate (target: pull-out ≥ 20 N with the base hanging, T4)
Model: each rib is pushed out by δ = 0.25 (rigid tumbler). The 1.6 ring bends between the two neighbouring pads like a beam fixed
at both ends with a centre load (fixed–fixed beam, centre load: k = 192EI/L³, M_max = PL/8; standard beam tables, e.g. Roark/Shigley).
Span L = 2π·R_m/8 = 2π·37.1/8 = 29.1, width b = crest length 8.0, t = 1.6.
- I = b·t³/12 = 2.73 mm⁴ → k = 192·3500·2.73/29.1³ = **74 N/mm**, so N ≈ **18.5 N per rib** at δ = 0.25. The ring curvature and the
  ring material above and below the crest make it stiffer, so take 2× as the upper bound: **N_total = 8·N ≈ 150–300 N**.
- **Pull-out F = μ·N_total ≈ 30–60 N at μ 0.2 and 45–90 N at μ 0.3; nominal ≈ 37 N** (μ 0.25, lower k). The ≥ 20 N target holds with
  margin at the nominal interference. The base weighs only a few N, so it hangs safely.
- **Insertion** F_in = N·(tan α + μ)/(1 − μ·tan α), with α = 9.8° (lead-in 3.5): **≈ 65 N (lower k) to 130 N (upper k)**. With the
  first 18° lead-in (2.0 long) it would have been 90–185 N, so the lead-in was lengthened to 3.5 before release. If insertion is
  too hard on the real tumbler, rebuild with `--interference 0.15` (all the forces scale linearly with δ).
- **No cracking:** ring bending σ = 12·E·δ·t/L² = 12·3500·0.25·1.6/29.1² = **19.8 MPa (ε 0.57 %)**. It acts in the hoop direction,
  along the layers (in-layer strength ≈ 50 MPa assumed → SF ≈ 2.5; at δ = 0.375 it is 30 MPa, SF 1.7). Hoop membrane stress
  8·18.5/(2π)/(1.6·8) ≈ 2 MPa. Crest contact pressure 18.5/(1.0·8) ≈ 2.3 MPa, far below 60 MPa, so **the ribs do not crush: they
  work as flex ribs**, and the ring is the spring. The fit is therefore repeatable (the sleeve can be removed and reused). PLA relaxes
  under ≈ 20 MPa, though, so the grip will drop over days to weeks (re-test T4 after one week).
- **Sensitivity:** N ∝ δ, and the FDM radial tolerance (≈ ±0.1) is ±40 % of δ. That is why the sizing gauge exists. A gauge ring has
  a crest only 1.85 long and no cup around it, so it feels ≈ ¼ of the sleeve force. It finds the diameter, not the force.

### 13.5 Sizing procedure (no caliper needed)
Slide each gauge ring over the tumbler base, **printed top first** (the notched, chamfered side; the bed face points away), until it
is 17–25 mm above the base. Rate each ring: falls on freely / slides with light drag / needs a firm push / will not go on.
**`--tumbler-od` = D of the largest ring that needs a firm push.** If that ring only drags lightly, use D − 0.25. If a caliper is
available, use the OD measured 17–25 mm above the base instead. Then rebuild with
`python build_smartbottle_v4_3E.py --tumbler-od <D>` (SolidWorksMCP venv, run from %TEMP%). This writes the sleeve SLDPRT/STEP/STL
and the project `print/SB_PLA_H2S_sleeve_D<D×10>.gcode.3mf`; it took 203 s wall-clock. The sleeve alone prints in ≈ 48 min (20 g).

### 13.6 Verification (`exports/v4.3E/build_log.txt`, 2026-10-28)

| Check | Result |
|---|---|
| Interference, master assembly (at build and re-run on the saved file; sleeve D72 locked) | **0 interferences** |
| Overload stop (down) / lift-off (up) / key down / cradle floor ↔ Part 4 rim | **0.350 / 0.400 / 1.000 / 1.000** (all OK) |
| Sleeve lug top ↔ pocket ceiling (axial play) / sleeve floor ↔ cup floor | **0.400 / 0.000 (seated)** |
| Radial (design) | pad ↔ bore 0.20, lug ↔ pocket 0.30, lug overlap on the ledge 0.90, sleeve top 0.2 below the rim |
| M4 heads | Z 20: 16.0 clear of the bore; Z 35: 1.0 clear (head R38.5 vs R39.5). Counterbores 139.1 mm³ each (volume-checked). SolidWorks face probe: counterbore floors at Z 16.1–23.9 / 31.1–39.0, coaxial with the boss (Z 14–39) |
| Cut checks (mm³) | pockets 186.9 (expected 187.1), entry slots 569.3 (569.8), thumb notches 345.5 + 345.5, relief channels 543.7, flutes 220.3 |
| Bodies | cradle: 1 body, 54.2 cm³; sleeve D72: 1 body; 9 gauge rings: 1 body each; all STLs watertight (trimesh) |
| STL sections (trimesh) | sleeve minimum radius 36.25 below the ribs and 35.75 on the crest band, rising through the lead-in; pockets void at −5…26° (Y 43.5); entry slot void at 20–26° above them |
| Slices | `custom_parts_dfm.md` §1.5 (per-object layer tops: boss face 12.70, Part 4 stop 7.65) |

### 13.7 Wall sections and printability
Cup 3.5 (2.3 behind the slots), sleeve ring 1.6 (4 perimeters, Arachne), skirt 1.6 at the relief channels (unchanged). The v4.2
sections below 1.6 (fingers 1.8, groove land 1.2, scallop 1.05/1.25, collar 1.7) are gone. Cradle overhangs: the floor and the boss
as in v4.2 (tree_strong support). The pocket ceiling is a 1.2 flat overhang inside the cup: build-plate-only support cannot reach it,
and it prints unsupported. The slots and notches are vertical or open upward. Sleeve: floor on the bed, 45° rib ends, lead-in 9.8°
from vertical, lugs on the bed, 0.4 bottom chamfer against elephant foot.

### 13.8 Open after v4.3E
- **E-1** T3/T4 with the gauge → final `--tumbler-od`; T4 pull-out ≥ 20 N and insertion by hand on the printed sleeve; re-test after 1 week (creep).
- **E-2** Sleeve-lock feel: the 0.2 pad clearance and the 0.3/0.5 lug clearances are FDM guesses. Adjust `PAD_CLEAR` / `SLOT_CLEAR` after the first fit.
- **E-3** No detent against a CW twist (unlock). Add a 0.3 radial detent bump in the pocket if the sleeve unlocks in use.
- **E-4** Drip path through the Ø4.5 holes (T5).
- **E-5** Closed 2026-11-03: M4/M5 screws are in hand and used at the load cell (O40). The M3-only study is history.
- **E-6 (next CAD round) — TP4056 at 1 A.** The prototype charges at the stock 1 A from USB-C only (2026-11-03). Dissipation
  (5 V − V_bat)·1 A ≈ 0.8–2.0 W. The pocket sits under the live end: 2.0 PLA (Part 4 floor, Y 14–16) plus ≈ 6 air to the cell
  (Y 22), so O18's ≥ 3 mm gap holds, and the overload pad (Z 20–32) is the only PLA column above it.
  *Order-of-magnitude estimate, all values assumed:* board ↔ still air 1/(h·A) with h ≈ 10 W/m²K and A = 2 × 27.5 × 16.5 mm² gives
  ≈ 110 K/W; conduction through the 7.8 mm PLA pocket floor (k ≈ 0.15 W/m·K, ≈ 450 mm² contact) is ≈ 100 K/W. A PCB lying on the
  PLA can therefore run far above 50 °C, which would break R20 locally (and the TP4056 may thermally limit its current: check the
  datasheet). Whole base: outer area ≈ 0.022 m² → ≈ 5.7 K/W, so ΔT ≈ 11 K at 2 W, with a time constant ≈ 15 min (≈ 165 J/K): the
  load cell needs well over 120 s after charging to settle (firmware COOLDOWN).
  Proposed change: **1.5 mm rib stand-offs** under the PCB (pocket deeper by 1.5 if the measured module height needs it), a
  **vent grille in the +Z wall next to the USB-C window**, no PLA touching the IC. A quick test variant can use Orca negative parts
  for the vent slots. Acceptance: **B8 log, pocket floor and Part 4 floor underside ≤ 50 °C** (R20); fallback 0.5 A input limit.
- **E-7 (next CAD round) — tare switch:** enlarge the Part 5 switch pocket for the kit 12 × 12 switch (O37). Measure the body and
  plunger height first.
- **O44 option (not decided) — wiring fit.** The Ø86 × 14 base has no pocket for a perfboard or the Qi RX, the SuperMini is ≈ 12 tall,
  and a stray wire touching the cradle or the cell shunts the load. Options for the next CAD round: (a) one open electronics bay
  instead of the tight pockets, (b) Part 5 height 14 → 20 (one parameter), (c) a connector between Part 4 and Part 5 so the halves
  separate for debugging (the team solders wires straight onto the boards; no Dupont, no fine SMD). Build the harness on the printed
  Part 5 first, then decide.

## 14. v4.4: kit tare switch, wire paths, USB-C wall (built 2026-11-23)
Script `scripts/build_smartbottle_v4_4.py` (copies of the v4.1 `build_part5` / `build_part4`, edited; v4.1/v4.2/v4.3E untouched).
Parts `SmartBottle_v4.4_Part5_Baseplate`, `SmartBottle_v4.4_Part4_MidChassis`; assembly with the v4.3E cradle + sleeve D72.0 and
the v3.0 diffuser. Exports `cad_models/exports/v4.4/` (STEP/STL, `build_log.txt`, renders in `inspection/`). E-6 (stand-offs) and
E-7 (switch pocket) of §13.8 are done here; the E-6 vent grille is not (see 14.1).
User data 2026-11-23: Part 5 stays H 14; groove dropped (rubber feet); switch body 12 × 12 × 3.7, pins +2.5, cap flange Ø13 × 1.3,
cap Ø11.4, cap total 5.7, body bottom → cap top 11.9; TP4056 board + socket = slight press fit in 28.5, 1 mm air per side, socket top
1 mm below the window top.

### 14.1 Part 5 changes (model X/Z, Y up)
| Item | v4.3E (= v4.1) | v4.4 |
|---|---|---|
| Underside groove R38–40.5 × 1.2 | yes | **removed** (rubber feet) |
| Battery pocket 56 × 22 × 10.5 | X −28…28 | **X −30…26** (`BATT_SHIFT` −2.0, the maximum allowed): room for the switch pins untrimmed |
| Tare switch | 8 × 8 pocket, Ø7.2 port | cap axis +X at **Y 7.3**; body pocket 12.4 × 12.4 at X 30.42–34.42, **open to the top**, floor Y 1.3; solid back ledge for abs(Z) < 4.75 (back face X 30.42, 4.4 thick to the battery pocket); pin zones abs(Z) 4.75–7.2, X 27.62–31.42 (2.8 deep, wall 1.62 to the battery pocket); 2 wire notches, 3 deep, into the battery end gap; flange pocket Ø13.4 at X 34.42–38.02 (U, open top); cap hole = **U-slot Ø11.8** from X 38.02 outward, open to the top |
| Cap recess | — | `CAP_RECESS` 0.3 measured **at the cap rim** (surface X 42.62 at Z ±5.7) → cap top X 42.32, 0.68 below the surface at the centre; the cap never stands proud |
| USB-C pocket | 18.5 × 28.5 × 6.2, square corners | PCB zone Z 13–40.5 with **1 × 1 chamfers**; socket nose 10.0 wide at Z 40.5–41.5, Y 7.8–13, under a **lintel** Y 13–14 (2.5 radial); window **10.0** × 4 (was 9.5, so the nose and window jambs coincide) |
| E-6 stand-offs | — | channel X ±6.75 is 1.5 deeper (floor Y 6.3); the 2.5-wide side ledges carry the PCB edges at Y 7.8 (≥ 0.5 bearing at 1 mm lateral shift), 1.5 air under the IC. Ledges instead of free ribs because Part 5 prints upside down (ribs would hang in air). No vent slots (the Orca negative-part option stays open) |
| Wire well | — | X −15…−9.25, Z 15–21, depth 6.2 (= PCB-zone depth, keeps the −X ledge whole), joined to the TP4056 pocket |
| IMU/switch trough | — | Z −14…−11, X −9…26, 3 deep: from the battery +X end gap along the HX711 pocket's battery-side edge |
| Ring bulk capacitor | — | 220 µF radial (2026-12-02, was 470 µF; pocket unchanged) **Ø6.3 × 11, assumed (user decision 2026-11-23), verify at fit-up**, +0.4 → pocket 6.7 × 11.4 × 6.7 lying (axis Z) at X −38.4…−31.7 (1.7 to the battery pocket), + 100 nF zone 4 × 4 × 4 at the +Z end. In Part 5, directly under the Part 4 ring-feed notch D: in Part 4 the crescent between the R33 spigot wall and the ESP32 pocket (X −28.25) is only 4.75 wide, so a Ø6.7 part cannot lie there |

### 14.2 Part 4 changes (local Y = assembly Y − 14)
| Hole | v4.3E | v4.4 | Lands in (Part 5) |
|---|---|---|---|
| A | (−11, 26) Ø8, 2.2 sliver over the pocket | **(−12, 18) Ø6** | well + TP4056 pocket, 100 % |
| B | (−13, −27) Ø8 | **(−12.7, −26.4) Ø8** (0.7 radially inward: at the old position the hole cut the R33–35 spigot wall to 1.05) | HX711 pocket, 100 % |
| IMU | — | **(23, −11.35) Ø3.5** (1.60 to the IMU boss edge Z −8) | battery end region + trough, 100 % |
| O16 tie anchor | — | **2 × Ø2.2 at (−10.7, −16) / (−10.7, −20)**, 1.6 from the fixed-end pedestal, beside the M5 block | HX711 pocket, 100 % |
| LED notch D | (−33.5, 0) | unchanged | ring-capacitor pocket, 95 % |

Hole A: 2.53 to the insert boss, 2.65 to the load-cell side (X −6.35). Optional harness tray 15 × 8 for the divider resistors:
**no room** next to the ESP32 pocket. The largest free floor is ≈ 12 × 5 (X −28…−16, Z 10.6–15.8, between the pocket and the −X/+Z
boss), and a recess would leave a floor < 1.6. Not added; the resistors lie heat-shrunk in that zone.

### 14.3 Wire routing and assembly notes
- **TP4056 OUT/IN → well → hole A → ESP32.**
- **Superseded 2026-11-26 (user):** the IMU wires no longer use the IMU hole. They run on the Part 4 floor under the load cell,
  straight to the ESP32, taped flat (floor Y 16, cell underside Y 22, ≈ 5 mm clear). The IMU hole stays in the model, unused.
  The trough now carries only the switch pair. `electronics/schematics.md` §3.7 is authoritative for the routing.
- **Switch → pin-zone notches → battery +X end gap → trough → HX711 pocket → hole B → ESP32.** *(v4.4 original: IMU → IMU hole → end gap → trough → …)*
  The IMU/switch path runs in Part 5 (Y ≤ 14), under the 2.0 Part 4 floor and ≥ 8 mm below the cell underside (Y 22). Above the
  floor it exists only between the IMU and the IMU hole (X ≥ 21.25, ≥ 15 mm from the cell side X 6.35). Hole B is beside the fixed
  block (Z −22.4…−30.4), 2.35 from the cell side, ≥ 9 mm from the flexure (Z > −13) and > 45 mm from the live end. So the route keeps
  ≥ 2 mm from the flexure and the live end.
- **Load cell → tie anchor (cable tie through the two Ø2.2 holes, around the cable on the fixed side) → hole B → HX711.** The tie loop
  runs under the Part 4 floor through the HX711 pocket: it needs ≈ 1 mm air above the HX711 (pocket 4 deep, module height O2 unmeasured).
  Ø2.2 takes a ≤ 2.0 mm micro tie or lacing cord, not a 2.5 mm tie.
- **HX711 orientation / separation:** the module's long axis is X, perpendicular to the cell, so neither short end is nearer the fixed
  end (both at X ±18). Put the **A+/A− (input) end at −X** (under hole B: short analog drop) and the output end at +X, where the
  digital bundle enters from the trough. **The digital bundle must not run alongside the twisted analog pair; crossing at 90° is OK.**
  Inside hole B they share the opening (≈ 15 wires, electronics 2026-11-23).
- **TP4056 goes in nose-first:** tilt the board, slide the USB-C socket under the lintel into the nose, then press the back end down
  onto the ledges (press fit along the 28.5 length).
- **Switch:** fit the cap on the switch, then drop switch + cap in from above as one unit (pins toward −X, pin rows at ±Z). The LED
  ring and the Part 4 floor close the slot from above (body top Y 13.3, 0.7 below Part 4). A closed round cap hole could not be
  assembled: the Ø13 flange does not pass the Ø11.8 hole and the stem cannot be engaged from inside.
- **Ring capacitor:** lies in the Part 5 pocket under notch D; leads up through the notch to the ring pads.

### 14.4 Verification (`exports/v4.4/build_log.txt`, 2026-11-23)
- Every pocket cut is volume-checked (`cut_checked`). Part 5: 1 body, 54 362 mm³; Part 4: 1 body, 23 980 mm³.
- **Assembly: 0 interferences** (v4.3E cradle + sleeve D72.0, diffuser, COTS incl. the new switch and TP4056 envelopes; the old v3
  17.3 × 28.15 TP4056 block clipped the chamfers and was replaced by `COTS_TP4056_USBC_v44`). Gaps **0.350 / 0.400 / 1.000 / 1.000**
  (overload, lift-off, key-to-floor, cradle-to-rim): unchanged.
- **Hole-overlap check** (`holes` step): all Part 4 floor openings ≥ 95 % over a Part 5 cavity (table 14.2).
- **Wall check, STL sections** (opening test at Y 2/4/7/8.4/10/11/12/13.5): no region < 1.6 at the USB-C corners (web 1.67 at the
  chamfer ends), at the switch (pin zone → battery 1.62; flange lip 4.6) or at the ring capacitor (1.7). Part 4 floor: none.
  **Exceptions:** the sill in front of the socket nose, Y 7.8–9 (below the window), 1.2–1.5 radial (the 28.5 pocket length is a user
  constraint); floors under the switch body 1.3, the flange pocket 0.6 and the cap slot 1.4 (no load; top skins in the inverted print).
- **Print:** `print/SB_PLA_X1C_part4_part5_v44.gcode.3mf`: X1C, Generic PLA, 0.2 layers (Part 4 7.2–7.8 @ 0.15), 4 walls, Arachne,
  Part 5 upside down, no support: **2 h 33 min 50 s, 65.77 g** (Orca estimate). Orca lays 4 wall lines across the 1.67 web at the
  USB-C chamfer ends (G-code ray count; object orientation fitted to ≈ 1°, so it is indicative). The Part 5 E-6 channel floor
  (z 7.7), battery floor (z 10.5) and switch floor (z 12.7) fall between 0.2 layers: ±0.1 on those depths.
- **Not verifiable in CAD:** cable latch depth in the 1.5 window frame, cap feel and recess, nose-first insertion, the 12 × 12 pin
  layout (12.5 × 5.0 assumed), HX711 height under the tie loop. Check on the print with the real parts.
