# Proposal — M3-only fixings for the load cell (feasibility study, 2026-10-26)

**Status:** study only, no CAD rebuilt. Decision for the user / orchestrator (see §8).
**Trigger:** the DeviceMart order contained only the M3 kit (stainless SHCS M3, 12 lengths 4–30 mm, plus M3 nuts) and
10 AMTEC Spredsert M3 × 5 inserts. The M4 × 10 (×2) and M5 × 10 (×1) for the load cell are not in hand (O38).
**Question:** can the VLT-LCS002 be fixed with M3 only, through its M4 / M5 tapped holes, inside the v4.2 geometry?

## 1. Inputs and assumptions

Coordinates: assembly frame, **Y up**, Y 0 = table; load-cell axis along Z (fixed end −Z, live end +Z). All values in mm.
Geometry is read from `scripts/build_smartbottle_v4.py` / `_v4_1.py` / `_v4_2.py` (Part 4 = v4.1 function, cradle = v4.2)
and the measured gaps in `cad_models/exports/v4.2/build_log.txt` (overload 0.350, lift-off 0.400, floor ↔ rim 1.000).

| Item | Value | Source |
|---|---|---|
| Load cell | Y 22.0–34.7, Z −40…+40, X ±6.35 | v4 script (`Y_LC`, `LC_H`), listing size, **assumed** |
| Cell holes | M5 at Z −35 / −20 (fixed), M4 at Z +20 / +35 (live), through | v4 COTS model, **assumed** (TAL220-like, not measured) |
| Flexure | double hole, Z −8…+8 | v4 COTS model, assumed |
| Part 4 fixed-end pedestal | X ±8, Z −34…−13, top Y 22.0 (cell seat) | v4.1 `build_part4` |
| M5 hole in the pedestal (Z −20) | Ø5.5 through Y 14–22; Ø10 counterbore Y 14–19 → head seat (a bridge) at **Y 19.0**, 3.0 PLA to the cell | v4.1 |
| Fixed-end wall window | X ±6.6, Z −41…−33.5, Y 22.0–**34.8** (ceiling 0.1 above the cell) | v4.1 |
| Overload pad | X ±5, Z 20–32, top **Y 21.65** (gap 0.35) | v4.1, build log |
| Live-end U-notch | X −8.5…+16.8, Z 32–42, floor **Y 21.0** (1.0 below the cell) | v4.1 |
| Part 4 below R 35 | floor top Y 16.0; spigot R33–35 to Y 21.8 | v4.1 revolve |
| Part 4 flange | land R35–36.8, underside **Y 19.8** (clamps the diffuser), 45° chamfer to R39.5 at Y 22.5; wall R36.5–39.5 to Y 38 | v4.1 revolve |
| LED ring / diffuser | ring R ≥ 35.5, Y 14–16.8; diffuser R ≥ 36, Y 16.8–19.8 | assembly stack |
| Cradle | floor underside **Y 39.0**; live-end boss X ±7, Z 14–39, Y 34.7–39; Ø4.5 holes Y 34.7–37.8; Ø7.9 counterbores Y 37.8–42.0; tray floor Y 42 | v4.2 build log |
| Part 5 under the fixed end | HX711 pocket X ±18, Z −36…−13, Y 10–14 (open to Part 4's underside) | v4.1 |
| Part 5 under the live end | TP4056 pocket X ±9.25, Z 13–41.5, Y 7.8–14 | v4 assembly |

**Fastener data** (standard nominal values; check the kit with calipers): ISO 4762 M3 head Ø5.5 × 3.0 · ISO 4032 M3 nut
5.5 AF, 2.4 thick, ≈6.0–6.35 across corners · ISO 7089 washer Ø7 × 0.5 (ID 3.2) · ISO 7093 large washer Ø9 × 0.8.
Thread limits: M3 6g major 2.874–2.980; M4 6H minor 3.242–3.422; M5 6H minor 4.134–4.334.
**Kit contents as reported:** SHCS + nuts only. **No low-head (DIN 7984) or button-head (ISO 7380) screws and no washers are
listed.** Low-head screws are not needed: every position below fits the 3.0 mm SHCS head. Washers are needed (§5).

**Load and material assumptions**
- Design load W = 1.5 kg × 9.81 = **14.7 N** at the stop (brief). Applied either at the axis (Z 0) or at the cradle rim, R 43
  on the cell axis (Z ±43, worst-case lever).
- Friction μ = 0.2 (assumed, all interfaces). Nut factor K = 0.2–0.3 (assumed; dry stainless is at the high end).
- Screw A2-70 (ISO 3506-1: R_p0.2 ≥ 450 MPa), stress area A_s = 5.03 mm² → yield force ≈ 2.26 kN.
- Printed PLA *(assumed generic values, not datasheet)*: E ≈ 3.5 GPa; compressive yield ≈ 50–60 MPa; sustained bearing
  stress ≤ **15 MPa** to keep room-temperature creep small (assumed rule, roughly a quarter of yield).

## 2. Does an M3 pass, and where would the nut and head sit?

An M3 passes both tapped holes freely (radial slop: **0.13–0.27 in M4**, **0.58–0.73 in M5**). It cannot engage the
thread, so every joint needs a nut or insert **on the far side of the cell**. Results per hole:

| Hole | Arrangement | Stack (Y) | Clearances | Verdict |
|---|---|---|---|---|
| **Fixed Z −20** | Screw from below, head on a washer in the existing Ø10 counterbore; nut on the cell top | head bearing 19.0 (+washer), cell 22.0–34.7, nut 34.7–37.1. **M3 × 18** + 0.5 washer → tip Y 37.5 (0.4 past the nut) | tip to the cradle floor 1.5 (1.15 at the overload stop). **M3 × 20 would hit the cradle floor (tip 39.5 > 39.0): forbidden** | **Feasible, no CAD change** (with an Ø9 washer) |
| Fixed Z −20, inverted | Head on the cell top (34.7–37.7), nut in the Ø10 counterbore | M3 × 20 → tip 14.7 (over the HX711 pocket) | head to the cradle floor 1.3 (0.95 at the stop) | Works, but the round counterbore cannot hold the nut: needs a hex trap (CAD) |
| Fixed Z −35 | — | Above: the head/nut reaches R 37.75 and hits the wall over the window (R ≥ 36.5, Y ≥ 34.8). Below: at R > 35 only ≤ 2.2 of PLA is left under the cell (window floor/flange over the diffuser and the LED ring) | no room for a 2.4 nut, a 3.0 head or a 6 deep insert pilot | **Not feasible** without a Part 4 redesign |
| **Live Z +20** | Screw from the tumbler floor, head on an Ø7 washer in the Ø7.9 counterbore; nut under the cell | head bearing 38.3, head top 41.3 (0.7 under the tray). **M3 × 20** → nut 22.0–19.6, tip 18.3 | the nut (Z 16.8–23.2) overlaps the overload pad (Z 20–32), so **the pad must be notched**; tip to the Part 4 floor (16.0) 2.3, or 1.95 at the stop. M3 × 18 engages only 1.7 of the nut: too short | **Feasible with changes** (pad notch, nut access) |
| Live Z +35 | Nut under the cell | Only 1.0 to the U-notch floor (Y 21.0). The nut needs Y 19.6 (19.25 at the stop), which cuts through the 1.2 flange land into the diffuser (R ≥ 36, top 19.8); the nut spans R 32.25–37.75 | — | **Not feasible** as a clamp. Possible as a **locating pin**: M3 × 14 from above, no nut, tip Y 24.3 (3.3 above the notch floor) |

**Consequence:** with M3, each end has **one** clamping screw (fixed Z −20, live Z +20). The fixed end is as it is now
(one screw, O4). The live end loses its second screw. The window ceiling (0.1 over the fixed-end tip) stays as the tip hold-down.
**Using both fixed-end holes (to improve O4) is not possible with M3** in v4.2.

## 3. Load path checks

- Nothing new touches across the weighing junction **if** the live-end nut and tip keep ≥ 1 mm to Part 4 everywhere (pad-notch
  walls, floor): they move with the live end. The fixed-end nut and tip sit under the floating cradle floor with 1.15 left at the
  overload stop. The tip is the closest point; a longer screw (M3 × 20) at the fixed end is a shunt.
- The cradle floor ↔ Part 4 rim gap (1.0) and the 0.35 / 0.4 stops do not change.

## 4. Required vs available preload

Model: rigid-body tipping of the clamped face about its edge. The screw must hold the far side down (no joint opening).

| Joint | Pivot edge | Screw arm | Load W at Z 0 | Worst rim load |
|---|---|---|---|---|
| Fixed, 1 × M3 at Z −20 | pedestal inner edge Z −13 | 7 | M = 191 N·mm → **27 N** | Z +43: M = 824 N·mm → **118 N** |
| Live, 1 × M3 at Z +20 | boss inner edge Z 14 | 6 | M = 206 N·mm → **34 N** | Z −43: M = 839 N·mm → **140 N** |
| Live, 2 × M4 (v4.2, comparison) | Z 14 | 21 (outer screw) | 10 N | 40 N |

- **Target preload:** 2 × 140 = 280 N after relaxation. With up to ≈ 40 % creep loss in the PLA (below), this means
  **≈ 500 N initial**.
- **Screw:** σ = 500 / 5.03 ≈ **99 MPa** vs 450 MPa yield → SF ≈ 4.5. The screw is not the limit.
- **Torque:** T = K·F·d = (0.2–0.3) × 500 × 0.003 = **0.30–0.45 N·m**. Hand torque on a 2.5 mm L-key easily reaches
  0.5–1 N·m *(assumed)*, which gives 1.1–1.7 kN and crushes the PLA. **The risk is over-tightening.** Tighten to ≈ 0.3–0.4 N·m
  (≈ 7–9 N at the end of a 45 mm key arm, *assumed key length*), or about **15° past snug** (joint stiffness ≈ 27 kN/mm,
  pitch 0.5 → 0.019 mm of stretch for 500 N).
- **Lateral slip:** friction capacity μF = 0.2 × 500 = 100 N (≈ 50 N after relaxation), well above a 15 N side load. OK.
- **Yaw about the single live-end screw:** a 14.7 N side load at the axis is 20 mm from the screw, so 294 N·mm. The friction
  torque is μF·r_f ≈ 0.2 × 500 × 3 ≈ 300 N·mm (*r_f ≈ 3 mm, assumed*). This is **marginal**. Tightening the collar by hand
  (≳ 1 N·m, *assumed*) **will** turn the cradle about the screw until a bayonet key hits Part 4 (1.0 tangential gap), and the
  cradle may stay there, which is a **shunt**. With 2 × M4 the screw pair carries this as a couple.

### PLA bearing under the head or nut (preload 500 N)

| Bearing face on PLA | Area mm² | σ at 500 N | Allowable F at 15 MPa |
|---|---|---|---|
| Head on the Ø5.5 fixed-end hole (as built) | **0** (head Ø5.5 = hole) | — falls through | 0 |
| Head on the Ø4.5 boss hole (as built) | 7.9 | 64 MPa ✗ | 118 N |
| Head on Ø3.4 | 14.7 | 34 MPa ✗ | 220 N |
| Ø7 washer on Ø4.5 (live end, fits the Ø7.9 counterbore) | 22.6 | 22 MPa (marginal) | 339 N |
| Ø7 washer on Ø3.4 | 29.4 | 17 MPa (≈ OK) | 441 N |
| **Ø9 washer on Ø5.5 (fixed end, fits the Ø10 counterbore)** | 39.9 | **12.5 MPa ✓** | 598 N |
| Ø9 washer on Ø3.4 | 54.5 | 9 MPa ✓ | 818 N |

For comparison, the planned M5 head (Ø8.5 on Ø5.5) has 33 mm² and the M4 head (Ø7 on Ø4.5) 22.6 mm². **The joint is limited by
the PLA bearing, not by the screw size,** so M3 + the right washer clamps as well as M4/M5 at a single screw.

**Creep / relaxation:** screw stiffness ≈ 62 kN/mm (A_s, 15.7 grip, E 193 GPa); the 3 mm PLA layer ≈ 47 kN/mm (40 mm²
assumed effective area); in series ≈ 27 kN/mm. A creep strain of only 0.3 % in the 3 mm PLA (0.009) loses ≈ 240 N, so the
40 % loss assumed above is realistic. The same is true for the M4/M5 design. Mitigation: re-torque after 24 h and after a week;
a split or wave washer in series (not in the kit) would cut the loss sharply.

## 5. Location / centring

The M3 is located by clamp friction, not by the screw:
- **Fixed end, along Z:** 0.58–0.73 radial slop in the M5 thread, so the whole cell + cradle can be set up to 0.7 off-centre.
  That uses up most of the 1.0 skirt gap. **X** is held by the window walls (±0.25).
- **Live end:** 0.13–0.27 in the M4 thread plus 0.76 in the Ø4.5 boss hole (0.3 if reduced to Ø3.4).
- **Assembly rule:** centre the cradle with four 0.8 mm shims in the skirt gap, then torque. Check the gap with feeler
  gauges afterwards (≥ 0.6 all round).
- **Optional yaw pin:** M3 × 14 in the live Z +35 hole with no nut, plus a Ø3.2 boss hole. That limits yaw to
  0.27 / 15 rad ≈ 1°, i.e. ≈ 0.8 mm at the keys (44 mm from the Z +20 screw) vs their 1.0 tangential gap. **Marginal.**
  Hold the cradle skirt by hand while tightening the collar in any case.

## 6. Alternatives

| Option | Verdict |
|---|---|
| **M3 + nut + washer** (§2, §4) | Best of the M3 options. Fixed end: no CAD change (Ø9 washer). Live end: pad notch + nut access. |
| **Spredsert from below at fixed Z −20** (pilot Ø4.2 × 6 from the Part 4 underside, 2 mm cap under the cell, screw from above) | The insert pulls up against a 2 mm cap with only ≈ 5–8 mm² of shoulder (insert OD ≈ 4.2–4.6, **assumed**). At 500 N that is 65–100 MPa, so it relies on the insert's expansion grip, whose pull-out in printed PLA is unknown. **Not recommended** unless a pull test on the insert coupon reaches ≥ 500 N. |
| **Spredsert from the top at fixed Z −20**, flush under the cell | The preload loop is all steel (head–cell–insert), so there is **no PLA creep in the preload**. The cell is then held down only by the insert's pull-out resistance, which needs ≥ 2 × 118 ≈ 240 N. Interesting, but it needs the same pull test. CAD: Ø4.2 × 6 pilot from Y 22 down, no counterbore. |
| Spredsert in Part 4 at the **live** end | **Forbidden:** it ties the cradle to Part 4 (a shunt). An insert in the cradle boss would need the screw from below, with the same pad notch and a filled counterbore. No gain. |
| Low-head screws | Not in the kit (SHCS only) and not needed. |
| Both fixed-end holes (O4) | Not possible with M3 (§2, Z −35). |
| **Buy M4 × 10 ×2 + M5 × 10 ×1** (O38) | Positive location by the thread, two screws at the live end, no CAD change. **Recommended for the product.** |

## 7. CAD changes needed if M3 is adopted (v4.3, not built)

1. **Part 4 overload pad:** Ø9 clearance pocket around (X 0, Z 20) down to the floor. The pad becomes Z 24.5–32 × X ±5 (75 mm², was 120).
   The stop face stays at Y 21.65.
2. **Part 4 floor:** Ø10 access hole at (X 0, Z 20), so a 5.5 mm nut driver can hold the live-end nut from below before Part 5 is
   fitted. It opens into the TP4056 pocket (O18: tape it if convection matters). Alternative without CAD: CA-glue the nut to the cell
   underside (torque capacity ≈ 0.5 N·m, *assumed* CA shear 15 MPa on ≈ 17 mm²). Marginal.
3. **Cradle boss:** Z +20 hole Ø4.5 → Ø3.4 (bearing + location); Z +35 hole → Ø3.2 if the yaw pin is used.
4. **Part 4 fixed end:** none with an Ø9 washer. Optional Ø5.5 → Ø3.4 for location (then an Ø7 washer is enough).
5. **Screw-length limits (N3):** fixed end **M3 × 18 max** (with a 0.5 washer under the head); live end **M3 × 20** (with a
   0.5 washer); pin **M3 × 14**.
6. Re-run the assembly interference check with head/nut envelopes (like `m4check`) and record it in STATUS.

## 8. Verdict

**Feasible with changes, but degraded. Use it as a bench/prototype fixing, not as the product joint.**
- One M3 per end only (fixed Z −20, live Z +20). The outer holes (Z −35, Z +35) are boxed in by the Part 4 wall, the flange,
  the diffuser and the LED ring.
- Preload ≈ 500 N at 0.3–0.4 N·m; washers are mandatory (Ø9 at the fixed end, Ø7 at the live end). The PLA bearing limits
  the joint, not the screw.
- The live end becomes a single-screw joint: yaw is held by friction only (≈ 0.3 N·m), which is less than the collar tightening torque.
- Recommendation: **buy the M4/M5 screws (O38)**. Until then, use the M3 + nut + washer stack for the bench (B4) and the
  first fit check. At the fixed end it needs no CAD change.

## 9. Measure first (on the real load cell and the kit)

1. **Holes per end** (2 + 2 assumed), and **through or blind**. **Blind holes kill the through-bolt option completely.**
2. **Thread:** M4 / M5 (minor Ø with calipers or a drill shank: M4 3.24–3.42, M5 4.13–4.33). Try an M3 through each hole.
3. **Positions:** distance of each hole from the bar end and the pitch (15 assumed; Z ±20 / ±35). Also the bar length and section (80 × 12.7 × 12.7).
4. **Faces around the holes:** flat, with no strain-gauge potting or cable exit within ≈ 3.5 of the fixed-end hole (the nut sits on the top face at Z −20).
5. **Kit:** which lengths exist (14 / 18 / 20 needed), nut AF and thickness, and whether washers are included. Spredsert OD and length.
