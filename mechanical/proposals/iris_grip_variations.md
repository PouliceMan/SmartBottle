# Iris grip — variations toward a high-performance version (study, 2026-11-03)

**Status:** proposal only. Follows `adaptive_grip_iris_study.md` (same day). No existing file was changed.
Calculations: `iris_variations_calc.py` (run 2026-11-03, `C:\Python314\python.exe`). All friction and material values are
*assumed* (same set as the first study: PLA E 3.5 GPa, μ PLA–steel 0.25, μ NBR–steel 0.6 `[verify by a pull test]`).

## Bottom line
- **The leap in performance comes from making the grip self-energising, not from a stronger clamp.** In every crown iris so
  far, holding force = μ × preload, so more performance means more crown torque, more stress and more creep. A self-energising
  element (sprag / cam cleat / climbing cam) turns the pull itself into clamping force: **pull-out is then limited by part
  strength, not by friction** (>100 N with 6 small cams, §4).
- **Give the contact face a logarithmic-spiral profile.** A log spiral has the same pressure angle α at every radius, so the
  self-locking condition tan α < μ holds equally at Ø70 and Ø74. A plain eccentric drifts from 11° to 24° over its stroke (§3),
  so it locks at one end of the range and slips at the other. This is the principle of the climbing-cam (SLCD) design.
- **The crown changes role:** it no longer has to produce the clamp force. It becomes the **release** (turn to open all cams),
  or a light preload. Torque into the load cell drops from ≈1 N·m to a few hundredths.
- **Your bending-stick idea finds its place here:** the elastic element is the bias spring that keeps every cam touching the
  tumbler, so the grip engages instantly with no backlash.
- **Recommended "high-performance" architecture: V5, the helical cam ring.** It has 6 log-spiral cams with NBR faces on pivots
  tilted ±45° (3 left-hand, 3 right-hand). It self-locks on pull-out **and** on twist in both directions, it releases on
  push-in (so insertion is easy) and with a crown turn, and it fits every tumbler in the Ø70–74 range without adjustment.
  **V4** (horizontal pivots, pull-out only) is the simpler first step and the right first test.

---

## 1. Load cases (one is new)

| Case | Requirement | Note |
|---|---|---|
| L1 Pull-out, base hanging | ≥ 20 N | T4 |
| L2 Insertion | Low hand force, one-handed | |
| **L3 Twist (lid screwed on or off while the user holds the base)** | ≥ 1–2 N·m *(assumed)* | **New.** Friction-only grips are marginal here: N 50 N with NBR gives only 1.05 N·m, N 50 N with PLA gives 0.44 N·m (§calc 1). If the user holds the *tumbler* to open the lid, the grip sees nothing |
| L4 Sideways knock (moment on the grip) | Tumbler must not tilt | Contact at two heights or over the full height |
| L5 Weighing | No force path from the tumbler to Part 4/5 except through the load cell; no torque wound into the cradle | Self-energising grips are internal to the cradle, so they cannot shunt |

## 2. Design space: six independent choices

| Axis | Options |
|---|---|
| A. Pivot axis | **vertical** (sprag against twist) · **horizontal tangential** (sprag against pull-out) · **tilted ±45° helical** (both) |
| B. Contact profile | straight · circular arc · eccentric disc · **log spiral (constant α)** |
| C. Hinge | steel pin (Ø2 dowel / M2) · **PLA flexure** (vertical-axis only: it then bends along the layers) |
| D. Actuation | crown preload (active) · **spring bias + crown release** (passive) · tumbler twist (no crown) |
| E. Lock | ramp self-locking · face spline · over-centre · **none needed** (self-energising) |
| F. Contact face | PLA · **NBR O-ring in a groove on the face** |

The first study (options D/D′) sits at: vertical/horizontal-free, straight, pin, crown preload, spline, NBR.

## 3. Why the log spiral matters
Log spiral r(θ) = r₀·e^{θ·tan α}: the angle between the radius and the surface normal is α everywhere.
Against the flat-ish tumbler wall the contact force then has the same lever arm ratio at every tumbler size.

| Profile | Pressure angle over the stroke | Self-locks? (NBR μ 0.6 → limit 31°; PLA μ 0.25 → 14°) |
|---|---|---|
| Eccentric disc r 5, offset 2 | **11.5° → 20.3° → 23.6°** as it turns | With PLA: only near one end. With NBR: yes, but the margin varies ×2 |
| Log spiral α 18° (NBR) | **18° everywhere** | Margin μ/tan α = **1.85** at every diameter |
| Log spiral α 13.75° (PLA, the classic climbing-cam angle) | 13.75° everywhere | Margin **1.02**: too thin for PLA on steel |

→ **A log spiral needs an NBR face** (or a measured μ ≥ 0.35 for PLA). Cam rotation for a reach of 3.0 → 6.5 mm: 136° at
α 18°, 110° at α 22°. That is fine, because a spring turns the cam, not the user.

## 4. Variations

### V1 Monolithic flexure iris (your tangential iris, refined)
- Cradle floor and 6 tangential sticks are **printed as one part**. Each stick hangs on a vertical PLA flexure (t 0.6, l 10,
  20 tall): ≈16–22 MPa at a 9–12° swing, **bending along the layers** (the strong direction). There are no pins and no slot
  backlash, and the flexure is also the return spring and the compliant stage.
- The crown (second part) drives the stick tips as in D′. Lock: face spline. The NBR tyre stays.
- **Performance:** friction-only, the same as D/D′ (pull-out ≈ 45 N, twist ≈ 1.6 N·m at N 75 N with NBR). **Main gain:**
  2 printed parts and no pins, so it is the simplest crown iris. Risk: PLA flexure creep (PLA relaxes above ≈ 20 MPa).

### V2 Twist-sprag iris (no crown needed to grip)
- Vertical pivots, **log-spiral tip faces**, light spring bias. Insert the tumbler and twist it ≈ 10–20°: the sticks wedge.
- **Grip from the twist:** 0.5 N·m → N 35–44 N → pull-out 21–26 N; 1.0 N·m → N 71–88 N → pull-out 42–53 N (α 18–22°, NBR).
- Twist in the locking direction is self-energising (very strong). **Twist the other way unlocks it**, so a lid turned in that
  direction while the user holds the base loosens the grip. The crown is then needed as a ratchet anyway.
- Verdict: clever, but L3 one-way behaviour is a real weakness.

### V3 Two-stage crown iris
- Coarse: crown + self-locking ramp sets the size (any Ø70–74). Fine: a small over-centre lever per stick, or one lever on
  the crown, adds the last 0.5 mm of squeeze with a definite "snap".
- **Performance:** high, repeatable preload (set by geometry, not by hand torque), lock without teeth.
- Cost: 2 mechanisms in series, more parts. Still friction-only for L1/L3.

### V4 Cam-cleat ring (horizontal tangential pivots) — the simple self-energising version
- 6 log-spiral cams (α 18°, NBR O-ring CS 1.5 in a face groove, reach 3.0 → 6.5) on Ø2 steel dowels, tangential and horizontal,
  pivots at R41.5, ≈ 20 mm above the tumbler base. One elastic band (O-ring) around the cam tails = bias spring.
- **Insertion:** pushing the tumbler down drags the cams open, so it slides in against the bias spring only.
- **Pull-out:** self-energising. At 100 N pull: normal force per cam 51 N, pivot pin load 54 N, bearing on a 2 × 6 PLA hub
  4.5 MPa (fine). Holding is limited by part strength, so **≫ 20 N**.
- **Release:** the crown turns ≈ 15°; ramps under it press the cam tails down → all cams open → lift the tumbler out.
- Twist (L3): friction from the bias + residual jam force only, so weak, unless the user holds the tumbler (usual).
- **Envelope: Ø89–91** (pivot R41.5–42.5 + boss + 1.6 wall). It does not fit Ø86 unless the cams are smaller (reach 2.5 → 5.5)
  or sit above the cup rim.

### V5 Helical cam ring — the high-performance candidate
- As V4, but the pivot axes are **tilted ±45°** in the tangent plane: 3 cams jam on "up + CCW", 3 on "up + CW".
- **Pure pull-out:** each cam sees cos 45° of the drag in its plane. The out-of-plane part must be held by friction, so the
  condition becomes μ/tan α ≥ 1/cos 45° = 1.41. **α 18° with NBR gives 1.85 → it locks.** α 22° (1.49) is too marginal.
- **Twist either way:** one set of 3 jams, the other set opens. **Push-in:** both sets open, so insertion is easy.
- **Release:** the crown, as in V4.
- Cost: pivots in tilted holes (pins pressed into the cradle; the cams print flat); 6 cams + 6 pins + 1 band + crown.
  The same envelope issue as V4.

## 5. Comparison

| | Pull-out | Twist (L3) | Insertion | User action | Printed parts / COTS | Envelope | Main risk |
|---|---|---|---|---|---|---|---|
| E sleeve (current) | 30–90 N (est.) | friction | 65–130 N push | none | 1 / 0 per size | Ø86 | One size per print |
| D′ pin iris | ≈45 N | ≈1.6 N·m | free | turn + push | 8 / 12 | Ø86 tight | Backlash, torque into the cell |
| **V1** flexure iris | ≈45 N | ≈1.6 N·m | free | turn + push | **2** / 6 | Ø86 | Flexure creep |
| V2 twist sprag | 21–53 N | one way only | free | twist the tumbler | 8 / 6 | Ø86 | Lid torque unlocks it |
| V3 two-stage | ≈45–60 N | ≈2 N·m | free | turn + snap | ≈10 / 6 | Ø86 tight | Complexity |
| **V4** cam cleat | **≫ 20 N** (strength-limited) | weak | spring only | none (crown to release) | 7 / 13 | Ø89–91 | Envelope, drips at the pivots |
| **V5** helical cams | **≫ 20 N** | **self-locking both ways** | spring only | none (crown to release) | 7 / 13 | Ø89–91 | Tilted pivots, envelope |

Values are estimates from the calculation script and the first study; μ and spring stiffnesses are assumed.

## 6. Risks of the self-energising family (V4/V5)
- **Weighing:** none from the cams themselves (all inside the floating cradle). The crown only releases, so there is no wound-up
  torque. After a lift the cams may hold the tumbler a fraction of a mm above the sleeve floor; the weight then goes through the
  cams into the cradle, still on the load cell. Re-tare behaviour must be checked on the bench.
- **Set-down shock:** the tumbler unloads the cams and drops onto the floor; the 0.35 mm overload stop takes the impact (as today).
- **Tumbler surface:** NBR faces, ≤ 51 N per cam at a 100 N yank, so no marking expected on stainless.
- **NBR face changes the effective spiral** (the rubber squeezes ≈0.2–0.4 mm): verify the lock angle with a single-cam coupon.
- **Drips/cleaning:** pivots and the band collect water. Make the cam ring a drop-in unit that lifts out with the crown (like
  the concept E sleeve).

## 7. Recommended path
1. **Single-cam coupon (≈30 min print, estimate):** one log-spiral cam (α 18°, NBR face) on a Ø2 pin in a block, against a
   piece of the real tumbler or a steel tube. Measure: does it lock at the tube's OD ± 2 mm, the pull at slip (if any), the
   insertion drag. This validates μ, α and the NBR effect in one test.
2. **V4 ring** with 6 cams + crown release, as a drop-in in place of the concept E sleeve (cradle cup bore Ø79 must grow, so this
   needs a new cradle upper; decide Ø88–90 vs smaller cams first).
3. **V5** only if L3 (lid torque with the base held) turns out to matter in use.
4. Keep **V1** as the low-risk crown iris if the self-energising family fails the coupon test.

## 8. Decisions needed (user)
- Is a Ø88–90 base acceptable for V4/V5, or must it stay Ø86 (smaller cams, less margin)?
- Does the tumbler have a screw lid that is opened while it sits in the base (decides whether L3/V5 matter)?
- Approve the single-cam coupon as the next mechanical test?

## 9. Not verified
- No CAD, no print, no measured μ. Flexure creep and the NBR effect on α are untested.
- The ±45° helical condition (§V5) is a quasi-static estimate that treats the out-of-plane slip as plain Coulomb friction.
- The envelope numbers are arithmetic; the cam/boss/wall stack has not been laid out.
