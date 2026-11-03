# Proposal — Replace the slotted TPU liner (Part 1C) with a TPU grip ring + TPU floor tray

> **Superseded for materials 2026-10-26:** all printed parts are PLA and TPU is not allowed. The geometry (CR-1 groove, tray) stays in v4.2;
> the ring and tray materials are replaced per `v4_design_review.md` §12.2 (proposal). The calculations below remain valid for the geometry.

**Status:** **Approved → implemented in v4.2** (user approval 2026-10-19, PROJECT_STATE O30). Built by
`scripts/build_smartbottle_v4_2.py`; record in `v4_design_review.md` §11. Deviations from this proposal made during the build:
the M4 counterbores are Ø7.9 (they did not exist in v4.1, see §11 of the review), and an O31 head-passage scallop R3.75 was added.
The Concept A ring + C tray, all dimensions and CR-1 to CR-4 are as written below. The test STLs are now in `cad_models/exports/v4.2/`
(made in SolidWorks), and the Orca projects are in `mechanical/print/`. §8 lists the earlier trimesh files in `%TEMP%`, which are superseded.
**Author:** mechanical-expert.
**Baseline:** CAD v4.1 (`scripts/build_smartbottle_v4_1.py`, Part 1C from `build_smartbottle_v4.py`), checked against
`cad_models/exports/v4.1/SmartBottle_v4.1_Part1C_TPU_Liner.STL` and `..._Part1_Cradle.STL`.

**Coordinates and units:** mm, N, MPa. Assembly Y is up and Y 42 is the tumbler floor (the cradle shoulder). R is the
radius from the cradle axis. Part-local z is measured from the bottom face of the part, and every part prints with z up.

---

## 0. Summary

| | |
|---|---|
| **Recommendation** | Delete the 30 mm slotted liner. Replace it with **two simple TPU parts**: (1) a **continuous TPU grip ring**, 1.6 × 3.0 mm section, ID Ø74.0, which snaps into a new **0.6 mm groove on the inside of the finger tips**; (2) a **5 mm-high TPU floor tray**, Ø75.8, with a 1.0 mm floor that covers the M4 heads and catches drips. |
| Why | All of the grip happens in a narrow band at the finger tips, so a ring there does that job. The tray does the floor jobs. Neither part has a free-standing flap, so both print as low closed loops. |
| Cradle change | One CAD edit: **4 extra points in the existing Part 1 revolve profile**, which make the groove. No new feature and no change to the thread, slits, keys or load path. |
| Print (Orca 2.4.2, X1C 0.4, Generic TPU, 0.20 mm) | Ring **6 min, 1.3 cm³**. Tray **29 min, 5.7 cm³**. Test plate (tray + 3 ring sizes) **46 min, 8.8 cm³ / 10.9 g**. The current liner takes 1 h 01 min and 10.9 cm³. |
| Fallback (no cradle change) | Concept E: print the liner **without slits** and cut the slits by hand, using the cradle slits as a guide (§3.5). |

---

## 1. Root cause: why the current liner is hard to print

### 1.1 Geometry, verified against the STL
The STL is a watertight Ø76.0 × 30.0 cup with volume 10.98 cm³. Sections taken in trimesh give:

| z (local) | What the section shows |
|---|---|
| 0–1.0 | Solid floor disc, R 38.0 |
| 1.0–10.0 | One closed ring, R 36.95–38.0 (a continuous 1 mm wall, h/t ≈ 9) |
| 10.0–30.0 | **12 separate islands** (flaps) per layer, R 36.95–38.0, separated by 1.6 mm slits |

Each flap is 1.0 mm thick and 18.0 mm wide. That width is the arc pitch 2π·37.5/12 = 19.6 mm minus the 1.6 mm slit.
Each flap is 20 mm tall and stands free.

### 1.2 Quantified problems

| # | Problem | Number | Effect |
|---|---|---|---|
| R1 | **Free-standing flaps with a high aspect ratio** | h/t = 20/1.0 = **20** per flap, and each flap is attached along its bottom edge only | Every layer is laid on a soft, swaying tip. |
| R2 | **The flaps are very soft against radial nozzle and fan loads** | Flat-plate cantilever: k = 3EI/L³ with I = b t³/12 = 18·1³/12 = 1.5 mm⁴ and E_TPU = 30 MPa (`assumed`; the range for 95A-class grades is roughly 20–60 MPa and is not from a datasheet). At L = 20, **k ≈ 0.017 N/mm**, so **0.6 mm of tip deflection per 10 mN** of lateral load. At L = 10, k ≈ 0.14 N/mm. The flap's curvature (sagitta 1.1 mm) stiffens it by an unknown factor, but the order of magnitude stands. For comparison, an ASA finger is 6.6 N/mm (§4.2), about 400× stiffer. | A deflection of one line width (0.4–0.5 mm) produces offset layers, a wavy wall, and flaps that tilt and fuse across the slit. The part-cooling fan runs at 100 % in Generic TPU, and its airflow also pushes on the flap tips. |
| R3 | **12 islands per layer, so many retractions in TPU** | Orca: **27 retractions per layer (classic) and 34–35 (Arachne)** in the flap zone, against 5 per layer in the closed zone. That is **2 973 / 3 641 retractions** in the whole part, each with a 0.4 mm z-hop. | TPU is soft and oozes, so it retracts poorly. Strings form across the 1.6 mm slits, and blobs and seams form at 24 flap edges in every layer. The slits partly web shut and must be cleaned with a knife. |
| R4 | **The wall width is not a clean multiple of the bead width (classic generator)** | The default `0.20mm Standard @BBL X1C` process uses `wall_generator = classic`. It lays 2 walls of 0.42 mm, then **gap fill 0.14–0.26 mm wide in every layer** (Orca output). | Gap-fill lines under 0.25 mm are under-extruded and unreliable in TPU. Arachne fixes this with 2 beads of 0.49–0.53 mm and no gap fill. |
| R5 | **Insertion and alignment** (assembly, not printing) | The liner OD Ø76.0 is line-to-line with the Ø76.0 bore, and ASA shrinks 0.5–0.7 % (`assumed`, from `custom_parts_dfm.md`), so the bore is about Ø75.5. | A soft 1 mm cup with 12 flaps has to be pushed 30 mm deep, and its slits must be lined up with the finger slits by hand. The flaps catch and fold. |
| R6 | Overhangs | **None.** Every wall is vertical and the floor lies on the bed. The slit bottoms are the top of a solid wall, not ceilings. | Overhangs do not cause the problem. |
| R7 | Floor-to-slit junction | The slit roots have square corners at z = 10. The flap root strain at 2.2 mm of travel is 3tδ/(2L²) = 3·1·2.2/(2·20²) = 0.8 %. | This is low, but a square slit root in 1 mm TPU is a tear starter. It is a minor issue. |

### 1.3 What Orca actually does (current liner, rotated Z-up, X1C 0.4, Generic TPU, 0.20 mm Standard)

| Wall generator | Time (model) | Filament | Flap-zone toolpath | Retractions |
|---|---|---|---|---|
| Classic (profile default) | 1 h 00 min 29 s | 10.58 cm³ / 13.12 g | 2 × 0.42 mm walls + gap fill 0.14–0.26 mm | 2 973 |
| Arachne | 1 h 01 min 20 s | 10.86 cm³ / 13.46 g | 2 beads 0.49–0.53 mm, no gap fill | 3 641 |

Orca slices the part with no warnings. **The liner can be sliced, but it is mechanically hard to print.** The slicer cannot
see R1–R3. "Impossible" overstates it: with Arachne, slow speeds and luck it may print, but with flap wobble,
strings in the slits and a low yield. **Any redesign must avoid free-standing thin TPU flaps and many islands per
layer.**

---

## 2. What the liner does, and which functions a redesign must keep

| # | Function | Where it acts | Must keep? |
|---|---|---|---|
| F1 | **Size spacer:** it moves the grip range from Ø71.6–76 (bare ASA bore Ø76) down to ≈Ø69.6–74 | Finger tips, because only the tips touch the tumbler (§4.1) | **Yes.** The target tumbler is Ø70–73 (`assumed`). |
| F2 | **Friction and compliance:** grips with low clamp force and evens out finger-to-finger print error and tumbler out-of-roundness | Finger tips | **Yes.** Bare ASA fingers would bear on 3–4 high spots. |
| F3 | **Protects the tumbler** from the hard ASA finger edges (scratches on paint or coating) | Finger tips | **Yes** |
| F4 | **Covers the two M4 heads** (Ø8 × 4.2 counterbores at Z 20 / 35 in the tumbler floor) and gives the tumbler a quiet, non-slip seat | Floor | **Yes** |
| F5 | **Drip and condensation:** water must not reach the M4 holes, which lead straight to the load-cell live end | Floor + lower bore | **Yes** |
| F6 | Covers the whole bore, which is only cosmetic | Fingers, Y 52–67 | No. The bore below the tips never touches the tumbler. |

**Key insight (F1–F3):** a cantilever finger loaded at its tip by the collar cone deflects as
δ(ξ) = δ_tip·(3ξ² − ξ³)/2, where ξ is the distance from the root (Y 52) divided by L = 20. The fingers therefore close into a
cone and touch the cylindrical tumbler **only in a band a few mm below the tips**. The 20 mm flaps below that band do nothing for the grip.

---

## 3. Concepts

Every concept is checked against the same collet: 12 fingers 1.8 × 20 mm, bore Ø76, collar travel 6 mm × tan 20°
= 2.2 mm radial at the tip, and finger slits 1.6 mm that narrow to ≈0.45 mm at full travel.

### 3.1 Concept A — TPU grip ring in a finger groove (the user's ring idea), with a floor tray (C) — RECOMMENDED

- **Geometry:** a continuous ring, rectangular 1.6 mm (radial) × 3.0 mm (axial) section, ID Ø74.0, OD Ø77.2, with
  0.3 × 45° chamfers on both inner edges (tumbler lead-in). Full specification in §5.
- **How it is held:** an **internal groove 0.6 mm deep** cut into the finger inner faces, at Y 67.2–71.0 with a 1.0 mm full-thickness land at the tip.
  The groove has a flat bottom ledge, which takes the push-down drag when the tumbler is inserted, a 3.2 mm straight root,
  and a 45° top flank, which needs no support in FDM. The ring is sized line-to-line or slightly oversize on the
  groove root, so it springs outward into the groove like an internal snap ring. No adhesive.
- **Cradle change:** the groove only (CR-1, §5.3). At the groove the finger is 1.2 mm thick (see §4.3 for the check).
- **Grip:** the ring is the only contact with the tumbler. Range ≈Ø70.3–73.6 with the ring treated as rigid, and ≈Ø69.7 at the low end
  with TPU squeeze (§4.1). It protrudes 1.0 mm beyond the ASA, so the ASA tips never touch the tumbler (§4.1).
- **Print:** lies flat, 15 layers, one closed loop of 4 beads. **6 min, 1.3 cm³, 1.6 g**, 101 retractions in total.
- **Assembly:** fold the ring into a kidney shape, pass it through the Ø76 tip opening, and let it spring into the groove. This takes about 10 s and no tools.
- **Risks:** (a) under full clamp the continuous ring is hoop-compressed by ≈4.9 %, which adds ≈25 % to the collar effort
  (§4.2). The mitigation is to cut the ring once (split ring), using the same part. (b) If the ring is too small it may not stay seated, and if it is too large it
  waves inward. The mitigation is to print three OD variants (77.0 / 77.2 / 77.4). (c) The groove brings the fingers locally below the 1.6 mm rule
  (1.2 mm, low-moment zone, §4.3).

### 3.2 Concept B — Per-finger TPU pads

- **Geometry:** 12 pads, each 14 × 3 × 1.0–1.6 mm, one per finger tip, in 0.6 mm pockets on the finger inner faces.
- **How they are held:** pockets plus adhesive. A 1.8 mm finger is too thin for a mechanical dovetail. TPU bonds poorly to
  ASA with standard CA glue (`assumed`; a bond test would be needed).
- **Cradle change:** 12 pockets (one patterned cut). The finger thinning is similar to A.
- **Grip:** good locally. The pads move with their own finger, so there is no hoop strain, but the pads can rotate or peel.
- **Print:** 12 tiny islands, each about 1 min of material. The first layer is small but fine. Many retractions per layer.
- **Assembly:** 12 parts × glue per cradle. This is fiddly, the parts get lost, and the glue cures slowly.
- **Risks:** pads coming loose (no positive retention), glue squeeze-out, and the timeline (bond test plus cure).

### 3.3 Concept C — Short tray only (no slits), with bare ASA tips

- **Geometry:** the tray from §5.2 (Ø75.8 × 5 mm, 1.0 mm floor and wall). To keep F1, the finger tips get an
  **inward lip** that reduces the bore to Ø74 over the top 4 mm (a cradle change).
- **Grip:** ASA on the tumbler directly. Friction is lower (μ_ASA–steel is not known, `assumed` lower than TPU), there is no compliance, so only a few fingers carry load, and
  the hard edges can scratch the tumbler. F2 and F3 are lost.
- **Print:** easy. Cradle: the lip has a 45° underside chamfer and the fingers get stiffer at the tip.
- **Risks:** poor grip and tumbler marking. **This option fails F2 and F3.**

### 3.4 Concept D — No TPU: ASA grip ribs plus a COTS silicone/NBR O-ring

- **Geometry:** an O-ring in a finger groove. A gland for an O-ring of cross-section ≥1.5 mm typically needs a groove depth of
  ≈75 % of the cross-section (`assumed` rule of thumb; check the O-ring supplier's gland table). That gives a depth of ≥1.1 mm, leaving **≤0.7 mm of a 1.8 mm finger**. This is
  **not feasible**. Without the O-ring, D falls back to ASA ribs (= C).
- **Other drawbacks:** it needs a purchase (sizes and availability not verified, so a new order and a timeline risk), and the floor still needs
  a cover (F4 and F5).

### 3.5 Concept E — Keep the liner, but print it without slits and cut the slits by hand (fallback, zero CAD change)

- **Geometry:** the current cup with the slits deleted (one CAD edit in `build_part1c`). The wall may stay at 1.0 mm (Arachne
  2 × 0.5 beads). The part then prints as one closed loop in every layer (R1–R3 removed).
- **Slitting:** the slits need width. When the fingers close by 2.2 mm, the flap pitch at R 35.3 drops to 18.5 mm, so each slit
  must be ≥ **1.15 mm** wide (19.6 − 18.5) or the flap edges collide and the liner wrinkles. A single knife cut is therefore not
  enough. Insert the solid liner, then cut along **both edges of each 1.6 mm cradle slit** with a scalpel, using the slit as the guide: 24 cuts × 20 mm.
- **Risks:** the cut quality varies, the liner may be nicked while still in the cradle, the cut corners may tear, and the
  insertion problem R5 remains. The print takes ≈1 h.
- **Use when:** the groove change (CR-1) is rejected, or a cradle has already been printed without the groove.

---

## 4. Supporting calculations

### 4.1 Grip range with the ring (Concept A)
**Assumptions:** fingers are straight cantilevers clamped at Y 52, loaded at the tip by the cone, with δ_tip = 2.2 mm at full travel.
The ring is treated as rigid in the first column. The TPU can squeeze ≈20 % of its 1.6 mm radial section, about 0.3 mm per side (`assumed`).

| Point | Y | ξ = (Y−52)/20 | (3ξ²−ξ³)/2 | δ (mm) |
|---|---|---|---|---|
| Ring top inner edge (contact as the finger tilts inward) | 69.9 | 0.895 | 0.843 | **1.85** |
| Ring centre | 68.7 | 0.835 | 0.755 | 1.66 |
| Finger tip | 72.0 | 1.000 | 1.000 | 2.20 |

- Ring ID Ø74.0 (open) → **Ø70.3 at full travel** with a rigid ring, and **≈Ø69.7** with TPU squeeze.
- Upper limit: insertion needs tumbler OD < ring ID. If the TPU shrinks 0.5 % (`assumed`), the ID is ≈Ø73.6, so tumblers up to ≈Ø73.3 fit with clearance.
  The target range Ø70–73 is covered. **The tumbler OD has not been measured yet (STATUS, measure list).** `R_RING_IN` is the tuning
  parameter: −0.2 mm moves the range down 0.4 mm.
- The ASA never touches the tumbler: from the ring contact to the tip the finger closes a further 2.2 − 1.85 = 0.35 mm. The ring
  protrudes 1.0 mm, less up to 0.3 mm of squeeze, which leaves ≥0.35 mm of margin.
- The ASA finger face below the ring (bore Ø76) is ≥1.5 mm away from a Ø73 tumbler, and the tumbler passes the ring before it reaches that face.

### 4.2 Forces
- ASA finger, straight-beam lower bound: I = 18·1.8³/12 = 8.75 mm⁴ and E_ASA = 2000 MPa (`assumed`, the same basis as the 2 %
  strain limit in v4 review §4), so k = 3EI/L³ = **6.6 N/mm**. That is ≈14 N per finger at the full 2.2 mm, or ≈170 N radial in total.
- Hoop compression of a continuous ring at full travel: ε = 1.85/37.8 = 4.9 %. With E_TPU = 30 MPa (`assumed`) and A = 4.8 mm²:
  N = EAε ≈ 7 N, which resists the collar with an equivalent radial load of 2πN ≈ **44 N** (≈25 % extra collar effort, only for the
  smallest tumblers). Cutting the ring once removes this, and the 12 mm gap that results closes to ≈0.4 mm at full travel. The ring is a closed loop of 1.6 × 3 mm
  TPU, so pre-buckling under hoop compression is limited by the confinement between the finger ledge, the groove root and the tumbler.
- Holding force: with μ_TPU-on-tumbler ≈ 0.5 (`assumed`) and ≥5 N per finger, the axial hold is ≥30 N. That is ample for a
  500 mL tumbler (≈5–8 N with water, `assumed`).

### 4.3 Finger at the groove (cradle structural check)
The finger is 1.2 mm thick over Y 67.2–70.4. The bending moment there, measured from the cone load at the tip (≈Y 71.75), is at
most ≈4.55/20 = 0.23 of the root moment. The section modulus is (1.2/1.8)² = 0.44 of the root value, so σ_groove/σ_root ≈ 0.23/0.44 =
**0.51**. Root strain 1.5 % (v4 review §4) → **≈0.8 % at the groove**, well inside the 2 % `assumed` limit. The 1.6 mm rule is
broken locally over a 3.8 mm band, in the same way as the accepted 1.8 mm fingers. This is a stress-justified exception.

**ASA print proof (coupon):** `asa_coupon.stl` is a 3 mm band plus 12 fingers 8 mm tall with the groove. Orca (X1C 0.4 profile as a
proxy for H2S No.14, Generic ASA, Arachne, 5 walls) gives **3 beads of 0.40–0.42 mm in the groove**, 2+ beads of 0.42/0.52 mm in the full
finger, **no support and no gap fill**, in 9 min 37 s for 3.9 cm³.

---

## 5. Recommended design: full specification

**Assumptions:** ASA shrink is 0.5–0.7 % with no slicer compensation (`assumed`, `custom_parts_dfm.md`). TPU shrink is
0–0.5 % (`assumed`; TPU shrinks much less than ASA, but the lab grade is not characterised). E_TPU = 30 MPa (`assumed`).
TPU 95A class is used, but **the lab's TPU brand and hardness are not confirmed**. Tolerances are ±0.15 mm on printed TPU and ±0.2 mm
on printed ASA (`assumed`, typical for FDM).

### 5.1 Part 1C (new) — TPU grip ring (`SmartBottle_v4.2_Part1C_TPU_GripRing`)

| Feature | Value | Tolerance / note |
|---|---|---|
| ID (`R_RING_IN` = 37.0) | **Ø74.0** | ±0.15. Tune after measuring the tumbler. Do not go below Ø73.8 if the tumbler is Ø73. |
| OD (`R_RING_OUT` = 38.6) | **Ø77.2** (= groove root) | Test variants Ø77.0 / 77.2 / 77.4. Choose the smallest that stays seated with the coupon upside down. |
| Radial section | 1.6 | 4 perimeters at 0.42 (Orca: 4 × 0.42, no gap fill) |
| Height (`H_RING`) | **3.0** | The groove root is 3.2, which leaves 0.2 axial clearance for Poisson bulging under hoop compression |
| Inner-edge chamfers | 0.3 × 45°, top and bottom | Symmetric, so the ring cannot be installed upside down |
| Outer edges | Square | The bottom must sit flat on the 0.6 mm ledge (a chamfer there would let it slide off) |
| Mass / volume | 1.6 g / 1.3 cm³ (Orca) | |
| Fit vs groove (worst cases) | ASA groove root Ø76.66–77.2 against ring OD Ø76.81–77.2 gives **−0.39 to +0.54 mm diametral**, i.e. the ring ranges from a slight clearance to a 0.7 % hoop pre-compression. Line-to-line or oversize keeps the ring pressed outward into the groove. | This is why the three OD variants are printed |

Local profile for `Builder.revolve` (x = R, y = local z, closed manually as the v4 liner is):
`[(37.3, 0), (38.6, 0), (38.6, 3.0), (37.3, 3.0), (37.0, 2.7), (37.0, 0.3), (37.3, 0)]`, with y_max = 3.0.
Assembly position: bottom at **Y 67.2** (bbox centre Y 68.7, because `AddComponent5` places the bbox centre).

### 5.2 Part 1D (new) — TPU floor tray (`SmartBottle_v4.2_Part1D_TPU_FloorTray`)

| Feature | Value | Tolerance / note |
|---|---|---|
| OD | **Ø75.8** | Against an ASA bore of Ø75.47–76.0 the fit runs from 0.1 radial clearance to a 0.33 diametral interference. TPU takes this by local compression, which gives a light press fit. |
| Floor | **1.0** (5 layers, all solid) | The tumbler stands at Y 43.0, as in v4.1. It covers both Ø8 counterbores (the outer one reaches R 39, and the part under R 37.9 is covered). |
| Rim | 1.0 wall, **5.0 high** total (Y 42–47) | ID Ø73.8, a closed loop with h/t = 5. It holds drip water above the floor in the annulus between the rim and the tumbler: π(36.9² − r_t²)·4 mm ≈ 0.4 mL (Ø73 tumbler) to 1.7 mL (Ø70). That is a backup only; the ring diverts most of the water (see the drip path below). |
| Inner floor-rim corner | 0.5 × 45° fillet chamfer | Strength and cleaning. It narrows going up, so it is not an overhang. |
| Mass / volume | 7.0 g / 5.7 cm³ (Orca) | |

Local profile: `[(0, 0), (37.9, 0), (37.9, 5.0), (36.9, 5.0), (36.9, 1.5), (36.4, 1.0), (0, 1.0), (0, 0)]`, with y_max = 5.0.
Assembly position: bottom at **Y 42.0** (bbox centre Y 44.5).

**Drip path (F5) with A+C:** the continuous ring touches the tumbler all the way round, so condensate running down the tumbler pools on top of the ring
and **leaves through the finger slits above the ring** to the outside of the fingers. From there it runs down the collar and threads to the shoulder,
then down the skirt OD to the O17 drip edge, which is the outside path that v4.1 already has. Anything that passes the ring lands in the tray, above the
cradle floor. No path leads to the counterbores. *Not tested.*

### 5.3 Change requests for the CAD builder (cradle and assembly)

> Suggested as revision **v4.2**. The builder agent applies them; nothing was changed by this proposal.

**CR-1 — Part 1 Cradle: grip-ring groove (inside the existing base revolve).**
In `build_part1` (`build_smartbottle_v4_1.py`), add four points to the `b.revolve([...])` profile between `(R_BORE, Y_TIP)`
and `(R_BORE, F)`. The Front sketch maps x = R and y = assembly Y:

```
(R_BORE, Y_TIP),
(R_BORE, Y_TIP - RING_LAND),                                   # (38.0, 71.0)  1.0 mm full-thickness tip land
(R_RING_GROOVE, Y_TIP - RING_LAND - RING_CHAMFER),             # (38.6, 70.4)  45° top flank, needs no support
(R_RING_GROOVE, Y_TIP - RING_LAND - RING_CHAMFER - RING_ROOT), # (38.6, 67.2)  straight root 3.2
(R_BORE, Y_TIP - RING_LAND - RING_CHAMFER - RING_ROOT),        # (38.0, 67.2)  flat bottom ledge, takes insertion drag
(R_BORE, F),
```
New named parameters at the top of the script: `R_RING_GROOVE = 38.6`, `RING_LAND = 1.0`, `RING_CHAMFER = 0.6`,
`RING_ROOT = 3.2`. The 12 slits are cut afterwards, as now (R 36.5–41.5), and cut through the groove. Nothing else changes: thread, keys,
boss, flutes and skirt stay as they are. The minimum finger section becomes 1.2 mm at Y 67.2–70.4 (§4.3).

**CR-2 — Part 1C: replace the liner builder** with the grip-ring revolve in §5.1 (parameters `R_RING_IN = 37.0`,
`R_RING_OUT = 38.6`, `H_RING = 3.0`, `C_RING_IN = 0.3`). No cuts.

**CR-3 — Part 1D: new floor-tray builder** with the revolve in §5.2 (parameters `R_TRAY_OUT = 37.9`, `T_TRAY_WALL = 1.0`,
`T_TRAY_FLOOR = 1.0`, `H_TRAY = 5.0`, `C_TRAY_FIL = 0.5`).

**CR-4 — Assembly:** remove `Part1C_TPU_Liner`. Insert the grip ring at (0, 68.7, 0) and the tray at (0, 44.5, 0) (bbox centres).
Run the interference check, which should show 0: the ring OD equals the groove root line-to-line, and the tray has 0.1 radial clearance. Add to `measure`:
ring ID to the finger-tip bore (1.0 radial expected), and ring top to the groove top flank (0.2 axial).

**CR-5 — Documents (owner: mechanical):** `custom_parts_dfm.md` (replace the Part 1C section with 1C ring and 1D tray, and add the
groove to the Part 1 critical list), `v4_design_review.md` (§1 Y table, §2 parts, §4 grip range, §6 item 7), `cots_components.md`
M01 ("In liner" → "on the floor tray, gripped by the ring"), and `STATUS.md`.

### 5.4 Print settings — TPU X1C (lab No.01–02)

| Setting | Value | Note |
|---|---|---|
| Profiles | Bambu X1C 0.4 · **Generic TPU** · 0.20 mm Standard | Change the filament if the lab TPU is a named grade |
| Wall generator | **Arachne** | Avoids the sub-0.25 mm gap fill (R4) |
| Wall loops | 4 | Ring: 4 × 0.42 fills the 1.6 mm section completely. Tray: the rim prints as 2 beads, the floor as 5 solid layers. |
| Layer / first layer | 0.20 / 0.20 | |
| Nozzle / bed | 240 °C / 35 °C, textured PEI (profile defaults) | |
| Max volumetric speed | 3.2 mm³/s (profile) | This limits the speed. Do not raise it. |
| Supports / brim | None / none | The ring's first layer is 1.6 × 240 mm long. If its first layer lifts, add a 3 mm brim to the ring. |
| Orientation | Ring flat. Tray floor down. | |
| Filament | Dry before printing. TPU absorbs moisture and strings when wet (general practice). | |

### 5.5 ASA settings for the cradle change
Nothing new. The groove's 45° top flank and flat ledge print without support (coupon slice, §4.3). Keep the fingers at 100 %
perimeters, as `custom_parts_dfm.md` already specifies.

---

## 6. Decision matrix

Scores run 1 (poor) to 5 (best). The weights reflect the teacher's concern (printability) and the Monday-plus timeline.

| Criterion (weight) | **A ring + C tray** | B pads + tray | C tray + ASA lip | D ASA ribs / O-ring | E solid liner, hand-slit | Current liner |
|---|---|---|---|---|---|---|
| Printability (0.30) | **5** (closed loops, 6 + 29 min) | 4 (12 tiny islands) | 5 | 5 | 4 (closed loop, 1 h) | 1 |
| Grip function F1–F3 (0.25) | **4** | 3 (pads can peel) | 2 (no compliance, scratches) | 2 | 4 | 4 |
| Cradle changes (0.15) | **4** (4 profile points) | 3 (12 pockets) | 3 (tip lip) | 2 (groove infeasible) | 5 (none) | 5 |
| Assembly (0.15) | **4** (snap ring, drop-in tray) | 2 (12 glued parts) | 5 | 4 | 2 (24 knife cuts, alignment) | 2 |
| Timeline risk (0.15) | **4** | 3 (bond test, cure) | 3 | 2 (purchase) | 3 | 1 |
| **Weighted total** | **4.30** | 3.15 | 3.65 | 3.20 | 3.70 | 2.50 |

**Recommendation: Concept A + C (grip ring + floor tray).** Concept E is the fallback if CR-1 is rejected or a cradle without the
groove has already been printed.

---

## 7. Test plan

| Step | Printer | Print | Measure / accept |
|---|---|---|---|
| T1 | TPU X1C No.01/02, **≈55 min** | `plate.stl`: tray + rings OD 77.0 / 77.2 / 77.4 | Calipers, 4 angles: ring ID, OD and height; tray OD, ID and floor. Accept if within ±0.15 of nominal, there are no strings, and the first layer is clean. Record the TPU shrink. |
| T2 | ASA H2S No.14, **≈17 min** (book it, it is the only ASA machine) | `asa_coupon.stl` (groove coupon) | Bore at the tip land with calipers, giving ASA shrink. Seat each ring. **Choose the smallest OD that stays seated with the coupon held upside down and shaken.** The ring ID must be round to ≤0.3 (4 angles) with no inward waves. |
| T3 | — | Tumbler | **Measure the tumbler OD at 25–29 mm above its base** (the ring contact height is ≈26.9 mm above the tumbler floor at Y 43). If it is >73.3, increase `R_RING_IN`. |
| T4 | ASA No.14 + TPU | Full cradle (with CR-1) + collar + chosen ring + tray | (a) The collar reaches snug by hand on the real tumbler. (b) The ASA tips do not touch the tumbler (check visually or with a paper strip). (c) Pull-out with the collar clamped: hold ≥20 N (luggage scale; **proposed** acceptance value, no requirement exists). (d) 10 insert/remove cycles with the ring staying seated. (e) If the collar effort is high with a small tumbler, cut the ring once at one slit and repeat (a). |
| T5 | — | Assembled base | Drip test: pour 5 mL of water down the outside of the tumbler, wait 5 min, lift the tray, and check that the counterbores are dry. Note where the water came out. Check that the cradle still floats: 0.35 down-stop feeler and the weighing reading unchanged with and without the ring. The ring and tray sit on the floating side, so no new shunt is expected. |

---

## 8. Test files (temporary, not part of the repo)

Generated with trimesh 4 / numpy (all watertight, Z-up, centred on a 256 × 256 bed) and sliced headlessly with OrcaSlicer 2.4.2.
Folder: `C:\Users\poulv\AppData\Local\Temp\liner_prop\` (the generators are `make.py` and `coupon.py`; `%TEMP%` may be cleaned).

| File | Content | Orca result (model time, filament) |
|---|---|---|
| `plate.stl` | Tray + 3 rings (OD 77.0 / 77.2 / 77.4) | **45 min 55 s, 8.81 cm³ / 10.92 g** (Generic TPU, Arachne, 4 walls); total with printer start ≈55 min |
| `ring.stl` | Grip ring, nominal | 6 min 14 s, 1.32 cm³ / 1.64 g; 4 × 0.42 beads, 101 retractions |
| `tray.stl` | Floor tray | 29 min 01 s, 5.66 cm³ / 7.02 g; floor solid, rim 2 × 0.5 beads |
| `asa_coupon.stl` | ASA groove coupon (12 fingers × 8 mm) | 9 min 37 s, 3.90 cm³ (Generic ASA proxy on the X1C profile) |
| `liner_z.stl` | Current liner rotated Z-up (for reference) | §1.3 |

G-code: `s_plate\`, `s_ring\`, `s_tray\`, `s_coupon\`, `cur_cl\`, `cur_ar\` (`plate_1.gcode` in each).

---

## 9. Side finding (outside the liner scope, for the builder)

The outer M4 counterbore at Z 35 (Ø8) reaches R 39, while the bore is R 38. An M4 SHCS head (ISO 4762 dk = 7.0) centred at
R 35 reaches R 38.5, so it **cannot be lowered straight down the Ø76 bore**: it is 0.5 mm wider than the bore wall. It has to be tilted in, under a 1 mm
undercut of the band wall. Check this on the first cradle print, or move the hole pair 0.5–1 mm inward if the load-cell hole
positions allow it (they have not been measured yet).

## 10. Not verified
- The TPU and ASA prints themselves (only sliced). Shrink values, E_TPU, the friction coefficient, and the lab TPU grade and hardness are all `assumed`.
- The tumbler OD at the ring height (unmeasured), and therefore the real grip range.
- Ring retention, hoop-compression behaviour and collar effort. These are settled by T2 and T4.
- The drip path through the slits (T5).
- The ASA coupon was sliced with the X1C machine profile as a proxy for H2S No.14.
