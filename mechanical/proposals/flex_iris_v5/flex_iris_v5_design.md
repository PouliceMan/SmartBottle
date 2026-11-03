# Flex-stick iris v5: full design at the current Ø86 envelope (proposal, 2026-11-03)

**Status:** proposal only. No existing file was changed. Builds on `../flex_stick_iris.md`.
All geometry and numbers come from `flex_iris_v5_model.py` (run 2026-11-03 with `C:\Python314\python.exe`, shapely 2.1.2;
output in `results.txt`, plan views in `layout_*.svg`). **Result: all clash checks pass.**
Material and friction values are *assumed*: PLA E 3.5 GPa; sustained-stress limit 20 MPa; μ PLA–PLA 0.25, PLA–steel 0.25, PLA–PTFE 0.10.

## 1. Verdict
- **The mechanism fits in Ø86.** It also clamps every tumbler from Ø70 to Ø74 to 103–124 N with bare PLA, which gives a pull-out
  of 26–31 N (T4 needs ≥20 N) at 12–14 MPa stick stress. All moving parts keep ≥0.4 mm clearance over the full stroke.
- **Price:**
  - the tumbler stands **9.3 mm higher**;
  - the crown rim is at **Y81** (now Y72);
  - the cradle above Y42 is new (a v5 cradle upper; the lower cradle, Part 4 and Part 5 are unchanged).
- **The weak point is stick tilt, not bending.** The tumbler is Ø70–73 only about 17–27 mm above its base (`cots_components.md`
  M01), while the sticks are driven from below the plate. The result is a tilt moment that:
  - raises the crown torque by 29–72 %;
  - puts a cross-layer bending stress in the lower stick wall that the hand estimate cannot pin down (≈16–32 MPa in a plain
    2.2 mm wall).
  
  A flared, tapered stick base and PTFE tape under the stick edge are part of the design (§6). **An FEA run and one coupon must
  confirm this before any CAD.**
- **Measure the tumbler's OD profile at 5/10/15/20/25 mm above its base.** If the tumbler is cylindrical low down, the pad can
  move down (centroid 12 mm instead of 21 mm). That makes the tilt problem about 40 % smaller.

## 2. How it works
1. **Sticks:** 4 curved PLA sticks stand on a fixed guide plate. The tumbler stands on the same plate.
2. **Feet:** each stick has two feet at ±31°. The feet pass down through straight slots in the plate and sit in pockets in a
   **bridge** under the plate (1 × M2 × 6 per foot).
3. **Drive:** a Ø3 steel pin in the middle of each bridge runs in a spiral cam slot in the **crown floor**. The crown is a cup:
   its floor is the cam disc and its wall is the Ø86 outer skin.
4. **Clamping:** turning the crown pulls all 4 bridges inward along their sticks' mid-axes (0.06 mm per degree). The middle of
   each stick meets the tumbler and stops. The feet keep moving, so the stick bends: a simply supported beam with the tumbler
   as the centre load. **That bending is the clamp spring.**
5. **Lock:** the crown rests by gravity on a **120-tooth face gear** on the cradle floor (3° per tooth). To adjust, lift the crown
   1.5 mm, turn it, and drop it. The cam is self-locking when dry (β 6.2–7.2° < atan 0.25 = 14°), so the stick spring cannot
   back-drive the crown and the teeth carry only accidental knocks.
6. **Opening:** turn the crown back. The cam pulls the bridges, and with them the sticks, outward.

## 3. Vertical stack (assembly Y, table = 0)
| Y (mm) | Element |
|---|---|
| 42.0 | Cradle floor top (existing lower cradle; M4 heads in counterbores below it) |
| 42.0–42.9 | Cradle face-gear ring, R37–41.4, teeth removed at 90° ± 10° over the M4 counterbore |
| 43.0–45.5 | Crown floor (locked). Lifted: 44.5–47.0 |
| 43.2 | Bridge-pin tip: 2.3 mm engaged when locked, 0.3 mm above the cradle teeth |
| 47.0 | Underside of the guide-plate post bosses = crown up-stop (crown lift 1.5) |
| 47.2–49.8 | Bridges (0.2 mm below the plate) |
| 50.0–52.5 | Guide plate (rests on the hub and 3 posts, held down by 1 × M3) |
| 52.5–80.5 | Sticks. 52.5 is also the tumbler base plane |
| 67.5–79.5 | Contact pad (15–27 mm above the plate); the rest of the stick face is relieved 0.5 mm |
| 81.0 | Crown rim |

## 4. Parts
| # | Part | Key geometry | Print | Qty |
|---|---|---|---|---|
| 1 | **Cradle v5 upper features** (added to the v4.3E lower cradle; cup wall above Y42 removed) | Hub Ø16 from Y42 to Y50 with a hex top and an M3 pilot; 3 posts Ø5 at R17, 30/150/270°, up to Y50; face-gear ring z120, R37–41.4, truncated 90° V teeth 0.9 deep | As the existing cradle | 1 |
| 2 | **Crown** | Wall R41.4–43.0 from Y43 to Y81 (outer knurl); floor 2.5 thick, bore R8.3 on the hub; 4 spiral cam slots, 3.3 wide, R31.5 → 27.3 over 70°; 3 arc windows (70° + post) for the posts; z120 face teeth underneath | Upright, floor on the bed (the V teeth print as 45° overhangs) | 1 |
| 3 | **Guide plate** | R41.2 disc, 2.5 thick; 8 foot slots swept along each mid-axis (+0.2 clearance, open notches at the edge); hex recess on the hub, countersunk M3; 3 bosses Ø8 down to Y47.0 over the posts | Upside down (tumbler face on the bed, smooth) | 1 |
| 4 | **Stick** | Inner face = arc of radius 48.1 whose middle is at R37.5 open; ends 1.2 further out at the feet (LIFT); H 2.2, height 28; ends at ±39°, outer corners trimmed to R41.0; 2 feet 6 long × 4.2 radial, 4.3 below the stick; base flare (§6) | Upright, top on the bed (bending stress along the layers) | 4 |
| 5 | **Bridge** | Arc plate R27.5–37, 2.6 thick, trimmed to ±(45° line − 4.8 mm); 2 foot pockets 1.6 deep; Ø3 pin hole in the middle | Flat | 4 |
| 6 | Ø3 × 8 steel dowel (pressed into the bridge) | — | COTS | 4 |
| 7 | M2 × 6 self-tapping screw (bridge into foot) | Holds the stick down only; the drive force is taken by the pocket walls | COTS | 8 |
| 8 | M3 × 10 countersunk screw (plate into hub) | — | COTS | 1 |
| 9 | PTFE tape, 6 mm wide, on the plate top under each stick | μ ≈ 0.10, *assumed* | COTS | — |

## 5. Verification (from `results.txt`)
### 5.1 Clearances over the whole stroke (u = 0 → 4.2 mm, crown 0 → 70°)
| Check | Result | Need |
|---|---|---|
| Stick end ↔ neighbouring stick end | ≥ 2.30 | > 0.5 |
| Stick ↔ crown wall (R41.4) | 0.40 | > 0.15 |
| Web between plate foot slots | 5.66 | ≥ 1.2 |
| Bridge ↔ bridge / crown wall / post boss | 2.19 / 0.80 / 2.30 | > 0.5 |
| Crown floor web: cam ↔ cam / cam ↔ window / window ↔ window | 7.72 / 5.85 / 8.77 | ≥ 1.5 |
| Crown inner ring (bore → windows) | 5.9 wide | ≥ 1.6 |
| Bridge-pin tip ↔ cradle teeth | 0.3 | > 0 |

Two design rules came out of the clash check:
- Every part that moves along its own stick's mid-axis must stay on its side of the 45° lines over the whole 4.2 mm stroke.
  This limits the feet to about ±32° and trims the bridge corners.
- **4 posts do not fit:** four windows of 70° plus the post width overlap. 3 posts do fit.

### 5.2 Kinematics and contact
| Tumbler | Contact at u | Crown angle |
|---|---|---|
| Ø74 | 0.5 mm | 8° |
| Ø72 | 1.5 mm | 25° |
| Ø70 | 2.5 mm | 42° |
- Before bending, the gap away from the middle is 0.14–0.18 mm, so **the first contact is at the middle**.
- At 30 N per stick, LIFT / stick deflection = 2.4 (needs > 1.5), so **the contact stays central under load**.

### 5.3 Stiffness, clamp and lock (straight-beam formulas; the curved span is stiffer → FEA)
| Quantity | Value |
|---|---|
| Span between foot centres | 41.0 mm |
| k per stick: stick / bridge / in series | 60.6 / 453 / 53.4 N/mm |
| k total | 214 N/mm |
| Travel per tooth | 0.18 mm |
| Clamp added per tooth | **38 N**: one tooth always falls inside the 100–136 N window |
| Ø70 / Ø72 / Ø74 at the first tooth ≥ 100 N | 120 / 103 / 124 N clamp |
| Pull-out (bare PLA, μ 0.25) | 30 / 26 / 31 N |
| Twist capacity | 1.05 / 0.92 / 1.15 N·m |
| Stick bending stress at that clamp | 13.6 / 11.6 / 14.1 MPa (≤ 20 sustained) |
| Bridge bending | ≤ 15.7 MPa (straight-beam upper bound) |
| Pin bearing on PLA | 8.7 MPa |
| Crown torque, cam only, dry | 1.2–1.4 N·m |

## 6. Stick tilt: the governing problem and its mitigations
- **Statics:** the tumbler pushes each stick outward at the pad centroid (≈21 mm above the plate), while the stick is held in x
  at the bridge. The stick tips about the outer bottom edge of its middle. Because the stick is an arc, its feet sit 7.7 mm
  further in, and the bridge holds them down.

| Pad centroid | Couple per stick | Slop (0.2 bridge clearance) | Extra drag, dry PLA → crown torque | Same with PTFE tape |
|---|---|---|---|---|
| 21 mm (grip zone only) | 86 N (43 N per M2) | 1.5° = 0.54 mm at the pad | ×1.72 (≈2.0–2.5 N·m) | **×1.29 (≈1.5–1.8 N·m)** |
| 12 mm (tumbler cylindrical low down) | 52 N | 0.31 mm | ×1.43 | ×1.17 |

- **Stress across the layers in the lower stick wall** (the weak print direction):
  - foot root: 5 MPa (fine);
  - stick wall: depends on how far the moment spreads along the stick, which only FEA can tell. With the 21 mm centroid:
    - plain 2.2 mm wall: 16–32 MPa, **too high**;
    - base flared to 5.0 mm: 4–8 MPa.
- **Built-in mitigations:**
  1. **Base taper:** the stick widens from 2.2 at the pad bottom to 5.0 at the plate. Outward it grows 1.3 mm to R41.0 at the
     middle. Inward it adds a 45° fillet of 1.5 mm that sits in the tumbler's bottom-edge radius (*assumed* ≥ 3 mm: measure
     it). The taper also lengthens the tilt arm (6.4 → 7.7 mm).
  2. **PTFE tape** under the stick edge, **not on the cam:** with μ 0.10 the cam would no longer self-lock (5.7° < 7.2°), and the
     spring would push the crown up off its teeth.
  3. **Pre-leaned pad:** the pad face leans 0.5 mm inward at its top, so it stands vertical under load.
  4. **Bridge–plate clearance 0.1** instead of 0.2 if the print allows: this halves the slop.
- **Effect on the spring:** the taper and the tilt compliance change the clamp stiffness, and so the force per tooth, by an
  unknown amount (the taper stiffens it, tilt softens it). This is one more reason for FEA.

## 7. Assembly sequence (all from above, reversible)
1. Fit the cradle v5 on Part 4 and tighten the 2 × M4 (as today). Seal the M4 counterbores with a silicone dab (drips, §8).
2. Drop the **crown** over the hub at the open angle, with the 3 windows over the 3 posts. It rests on its teeth.
3. Build the **stick sub-assembly** upside down on the bench:
   - put the plate face down;
   - push the 4 sticks' feet through the slots;
   - press the pins into the bridges;
   - put each bridge onto its 2 feet and drive 2 × M2.
4. Turn the sub-assembly over and lower it: the 4 pins enter the open (outer) ends of the cam slots, the hex sits on the hub,
   and the bosses sit on the posts. **Check:** the crown must lift 1.5 mm and turn freely.
5. Fit the M3. Function test: lift, turn to 70°, check all 4 sticks close evenly; insert a Ø72 tumbler, close to the first firm
   tooth and drop the crown; check pull-out.
- **Disassembly:** reverse order. This is also the only way to reach the M4 screws.

## 8. Risks
| Risk | Effect | Mitigation / check |
|---|---|---|
| Stick tilt (§6) | Higher crown torque, stress across the layers, pad edge-loading | FEA (ANSYS shell or solid model of one stick + feet, EME3082) and a coupon |
| Crown torque goes through the load cell | 1.5–1.8 N·m on the VLT-LCS002 while adjusting (its torsion limit is not known) | Instruction: **hold the skirt (Y22–42), turn the crown**; this closes the loop without the cell. Check the overload stops carry torsion |
| PLA creep at 12–14 MPa | Clamp decays over weeks | Re-test pull-out after 1 week; one tooth restores 38 N |
| Gravity-only lock | The crown could ride up if it is knocked hard | Self-locking cam (dry) carries the spring load; optional O-ring detent between crown and hub |
| Drips through the slots and the cam windows | Water reaches the cradle floor and the M4 counterbores | Floor drains out under the crown wall (1 mm gap at Y42–43); sealed counterbores |
| Taller base (+9 mm) and higher tumbler | Centre of gravity, look, LED/IMU positions | Decide with the team (D2) |
| Curved span stiffer than the beam formula | More force per tooth (coarser lock) | FEA; if needed, use H 2.0 (k −25 %) |
| Plate support of the tumbler base | 73–83 % of the outer 3 mm ring is solid (slot notches) | Fine for a ≈5 N tumbler; check that it stands level |

## 9. Decisions needed
- **D1** Measure the tumbler: OD at 5/10/15/20/25 mm above the base, and the bottom-edge radius. This decides the pad height and
  the inward flare.
- **D2** Accept the +9 mm height (rim Y81) and the new cradle upper?
- **D3** Approve the next steps in §10, in that order.

## 10. Next steps
1. **FEA** of one stick with feet: pin the feet (driven), apply the tumbler as a rigid Ø72 cylinder at the pad. Read out k,
   tilt, the stress across the layers and the contact spread.
2. **Coupon** (≈1 h print, estimate): 1 stick + 1 bridge + a short plate sector on a block with an M3 jack screw instead of the
   cam, against a Ø72 tube. Measure force vs travel, tilt, slip force and drag with and without PTFE tape.
3. CAD (SolidWorks pipeline) only after 1 and 2.

## 11. Not verified
- No CAD, no FEA, no print.
- Stiffness is from straight-beam formulas; the tilt stresses depend on an assumed moment spread.
- μ, E and creep limits are assumed.
- Tumbler profile below the grip zone and bottom-edge radius are unknown.
- The SVG plan views were generated but not opened and inspected.
- The face-gear tooth form (90° V, 0.9 deep, pitch ≈2.0 at R39) is not checked for wear or FDM accuracy.
