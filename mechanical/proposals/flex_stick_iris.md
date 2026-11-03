# Flex-stick iris — long PLA sticks that clamp by bending (study, 2026-11-03)

**Status:** proposal only, third iris study of the day (after `adaptive_grip_iris_study.md` and `iris_grip_variations.md`).
No existing file was changed. Numbers: `flex_stick_iris_calc.py` (run 2026-11-03, `C:\Python314\python.exe`).

## User idea
Long curved sticks (overlapping at the ends), crown pins **outside** the sticks, the **middle** of each stick pressing the
tumbler so the stick bends and that bending is the holding force. Sticks are tall (axially wide) for a large contact
area and are printed so they bend along the layers. Crown locked by a gear-like face, engaged by pushing it down.
Possibly the sticks are a compliant part of one larger print.

## Verdict
**Yes, it makes sense, and it is the best crown iris so far:** with 4 sticks (span ≈ 60, h 2.8, height 24, bare PLA) a 1.0 mm
mid deflection gives **≈ 139 N total clamp at 16.5 MPa**: pull-out ≈ 35 N and twist ≈ 1.2 N·m with **no rubber**, and the stress
is low enough for PLA creep. Three changes to the idea are needed:

1. **Drive both ends of each stick, not one end with a fixed pivot.** With a pivot at one end the free end moves 2× as far as
   the middle (lever), so the end hits the tumbler before the middle does. When both ends are pushed in, the stick behaves as a
   simply supported beam with the tumbler as the centre load, which is exactly your "deflected in the middle".
2. **Longer sticks do not give more diameter reduction per degree of crown.** By virtual work, crown torque × rotation =
   clamp force × radial travel, so travel per degree is bought with torque, whatever the stick length. What length gives is
   compliance (≈1 mm of spring at a safe stress), contact area and fewer parts.
3. **The overlap should be radial and tapered, not stacked in height.** Bending moment is zero at the stick ends (simply
   supported), so each end can taper to h/2 = 1.4 and pass inside or outside its neighbour. The lap then costs no extra radial space,
   needs no overhang (every stick prints from the bed), and the ring is closed all round the tumbler.

## Mechanism (n = 4)
| Element | Design |
|---|---|
| Sticks | 4 arcs, span ≈ 60 mm between drive points, h 2.8 radial, b 24 tall, printed upright (bending stress along the extrusion lines). Curvature slightly flatter than the tumbler (ends 1.2 further out than the middle), so contact starts at the middle and **spreads outward as the load rises** (progressive, self-conforming) |
| Laps | Ends taper to 1.4; tail of stick i passes outside the head of stick i+1 |
| Crown | Separate ring with **4 roller pins** outside the laps (PLA roller Ø5 on a Ø2 steel pin), one pin pushes both overlapping ends. Pins run in a **cam slot** in the outer end, so the crown also pulls the sticks open |
| Cam profile | Two slopes: approach β ≈ 12° (no load, fast), clamp β ≈ 4° over the last ≈ 1.5 mm (fine, low torque) |
| Lock | Face gear, **z ≈ 120** (pitch 2.2 at R42), crown sprung up, push down to engage |
| Mid guide | Each stick needs tangential location at its middle: T-tongue in a radial floor slot, or compliant leaves (below) |

## Key numbers (straight-beam approximation; curved spans are stiffer → ANSYS check)
| Quantity | Value |
|---|---|
| Stick stiffness at the middle | k = 48EI/L³ = 34.7 N/mm per stick, **139 N/mm total** |
| Clamp at δ 1.0 | 139 N, σ = 6Ehδ/L² = **16.5 MPa** (≤ 20 sustained) |
| Pull-out / twist, bare PLA μ 0.25 | **35 N / 1.21 N·m**; with an NBR strip μ 0.6: 83 N / 2.9 N·m |
| Mid travel open → Ø70 clamped | 38.0 → 34.0 = 4.0 mm |
| Force per gear tooth, single slope β 8°, z 72 | 0.52 mm → **71 N per tooth: far too coarse** |
| Force per tooth, clamp slope β 4°, z 120 | 0.15 mm → **≈ 21 N per tooth** (±8 %) |
| Crown torque at 139 N, dry sliding ramp β 8° | 2.4 N·m (too high) |
| Crown torque, roller pin, clamp slope β 4° | **≈ 1.0 N·m** (μ_eff ≈ 0.25 × r_pin/r_roller = 0.1, assumed) |
| Radial stack at the laps, Ø74 open | R43.9 → **Ø88** (Ø86 is not reachable with h 2.8 + roller + wall) |

Sizing trend: 3 sticks (L ≈ 80) are too soft (44 N); 6 sticks (L ≈ 40) are too stiff (37 MPa at δ 1). **4 is the sweet spot.**
Stiff sticks make the gear lock coarse, so the fine clamp slope and the fine gear are not optional.

## Compliant one-print?
- **Bending: yes.** The sticks are the spring; that is where compliance helps.
- **Circumference change: no.** Closing from R38 to R34 shortens the circumference by 28 mm (7 mm per joint). An accordion flexure
  that takes this at ≤ 25 MPa needs ≈ 15 mm of radial depth; the room available is ≈ 3 mm. Hence sliding laps.
- **Mid guidance: yes, as flexures.** Two tangential leaves per stick (fixed-guided, t 0.6, l ≈ 38) give 4.5 mm of radial travel at
  ≈ 20 MPa, with negligible stiffness (≈ 0.06 N/mm) so they do not eat clamp force, and no slot backlash. They bend along the
  layers. **Then sticks + leaves + anchor ring are one support-free print from the bed**; the crown is the second print.
  Leaf layout under/behind the sticks still has to be fitted in CAD.

## Risks
| Risk | Mitigation |
|---|---|
| PLA creep at 16.5 MPa sustained | Re-test pull-out after 1 week; one gear tooth restores ≈ 21 N |
| Curved span stiffer than the beam formula (arch action if the laps bind) | Laps must slide freely; FEA of one stick in ANSYS (EME3082 skill set) |
| Torque into the load cell while tightening (≈ 1 N·m) | Hold the tumbler, not the base, while turning |
| Envelope grows to Ø88 | Accept, or h 2.4 (k −37 %) |
| Needs a new cradle upper (v4.3E cup bore Ø79 is too small) | The lower cradle, Part 4/5 unchanged |
| Drips in the laps and the gear | Laps self-wipe; drain holes in the gear seat |

## Next step
One stick + two drive blocks as a bench coupon (≈ 30 min print, estimate): press it on the real tumbler or a Ø72 tube with a
known displacement, measure force vs deflection and slip force. That gives the real k (curved span), μ and creep in one test.

## Not verified
No CAD, no FEA, no print. E, μ and creep limits are assumed. Roller friction model is a rough estimate.
