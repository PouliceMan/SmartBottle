# Adaptive tumbler grip — iris / crown concepts (study, 2026-11-03)

**Status:** proposal only. No existing document, script or CAD file was changed. Nothing here is in `PROJECT_STATE.md` yet.
**Question (user):** instead of one printed sleeve per tumbler (concept E), can one mechanism grip every tumbler in the
Ø70–74 range? Idea: sticks around the edge that move inwards when a crown is turned (camera-iris style), locked by pushing the
crown down; perhaps the sticks add holding power by being bent in the middle by the tumbler.

**Short answer**
- **Yes, the crown-driven stick iris is feasible inside the Ø86 envelope**, but only just (≈0.1 mm radial margin at Ø74 open,
  §3.4). Best embodiment: **6 loose sticks pushed in by ramp lobes on a rotating crown wall, self-locking ramp (β ≈ 8°) plus a
  72-tooth face-spline push lock, NBR O-ring "tyres" on the sticks** (option D below).
- **Bending the sticks does not add holding power by itself.** Pull-out = μ·N; N comes from the crown. What bending (compliance)
  *does* buy is important: it keeps preload when PLA creeps, it bridges the lock's tooth steps, and it follows tumbler taper.
  PLA sticks are too short (≈22 mm) to be a strong spring within a safe stress (≈4–9 N per stick, §4.2).
- **The real "extra holding power" comes from self-energising geometry (sprag / cam-cleat, option F)**: pulling the tumbler up
  wedges the grip tighter. That is the strongest alternative and can be combined with the crown as the release.
- **Keep concept E for the near-term prototype.** Build the iris as a separate mechanism test print first (§7).

---

## 1. Requirements and boundary conditions

| Item | Value | Source |
|---|---|---|
| Tumbler OD range | Ø70–74 (R35–37) | R2, `system_specification.md` |
| Pull-out with the base hanging | ≥ 20 N | T4 / O41 |
| Outer envelope | Ø86 (R43) | PROJECT_STATE §2.2 |
| Grip zone height | ≈17–25 mm above the tumbler base | `v4_design_review.md` §13.2 |
| Materials | PLA prints; elastomers only as COTS O-rings/feet | 2026-10-26 decision, O39 |
| Weighing | Everything that touches the tumbler must ride on the floating cradle; nothing may bridge to Part 4/5 | Load path, §13.3 |

**Assumptions** (all *assumed*, generic values, not measured):
- PLA E ≈ 3.5 GPa; allowable sustained bending stress ≈ 25 MPa (PLA creeps above ≈ 20 MPa; in-layer strength ≈ 50 MPa).
- Friction: PLA–stainless μ 0.2–0.3; PLA–PLA μ 0.2–0.3; NBR–stainless μ ≈ 0.6 `[verify: measure with a spring scale]`.
- Tumbler wall rigid; tumbler cylindrical in the grip zone (real tumblers often taper ≈1–2°, which matters, §4.3).
- Required radial stroke: open = R38 (1.0 mm insertion clearance at Ø74), closed = R34.5 (0.5 mm preload over-travel at Ø70)
  → **stroke 3.5 mm**.

Hand calculations: `iris_calc.py` (run 2026-11-03 with `C:\Python314\python.exe`, output reproduced below). Beam formulas:
simply-supported centre load δ = PL³/48EI, cantilever δ = PL³/3EI (standard beam tables, Roark / Shigley); wedge/friction
self-locking: β < φ = atan μ; band on a cylinder: total radial force = 2π·T; capstan e^{μθ}.

---

## 2. How much clamping force is needed

| Contact | μ (assumed) | N_total for 20 N | with SF 1.5 |
|---|---|---|---|
| PLA on steel | 0.20 | 100 N | **150 N** |
| PLA on steel | 0.30 | 67 N | 100 N |
| NBR tyre on steel | 0.6 | 33 N | **50 N** |

**Consequence:** a rubber contact cuts the required force ×3, and with it the crown torque, the stick stress and the creep.
Every crown option below assumes NBR contact (COTS O-ring), which is consistent with O39.

---

## 3. The user's concept: crown-driven stick iris

### 3.1 Why not a literal camera iris (blades)
A camera diaphragm is thin overlapping blades pivoting in one plane. For a tumbler grip:
- contact is on the **blade edge** (≈1 mm FDM), so the grip is a thin line, not 8–20 mm of height;
- overlapping 0.6–1 mm blades are at the limit of FDM and trap drips/dirt between them (R1, cleaning);
- the aperture is a polygon of arcs, so contact is uneven.
→ **Rejected as a grip.** Keep the *kinematics* (a ring rotation → many elements move radially together), not the blades.

### 3.2 Three ways to drive "sticks" from a crown

| Drive | How | Verdict |
|---|---|---|
| D1 Scroll (lathe chuck) | Spiral groove in a face plate, sticks in radial slots | Spiral at the top only tilts the stick; needs a second plate at the bottom → two linked plates, more height |
| D2 Pivot arms (true iris kinematics) | Each stick on an arm pivoting on a cradle pin, crown pin drives the arm | Good mechanical advantage, but arms need tangential space the R35–43 annulus does not have |
| **D3 Ramp crown (recommended)** | Crown = rotating outer wall with one internal ramp lobe per stick (like a roller freewheel). Turning it pushes each stick radially inwards along its whole height. Sticks slide in radial T-slots in the cradle floor | Simplest, full-height push, no linkage |

### 3.3 Option D layout (D3 ramp crown)
```
 TOP VIEW (6 sticks, open)                SECTION through one stick
          crown wall (rotates)                    crown wall
      .-'''''''''''''''''-.                   |  ramp lobe  |
    .'  /ramp\     /ramp\  '.                 |     /       |
   /   [S]           [S]     \                |[S]<-O-ring  |  <- stick pushed radially
  |  [S]    tumbler    [S]    |               |[S]  tyre    |
   \   [S]           [S]     /                |[S]          |
    '.                     .'          =======T-slot========|  <- cradle floor (floating)
      '-.................-'                       face spline + spring under the crown
```
- **Cradle (floating, v4.3E lower half unchanged):** cup floor with 6 radial T-slots; no cup wall above the floor. An undercut lip
  at the floor edge retains the crown.
- **Crown:** the Ø86 outer wall, 6 internal ramp lobes, knurled outside, ≈ 30 mm tall. Rotates on the floor lip.
- **Sticks:** 6 PLA bars ≈ 6 (tangential) × 3 (radial) × 22 mm, T-foot in the floor slot (cannot fall in), 45° lead-in on top so
  the tumbler pushes them outwards on insertion (no return spring needed). An **NBR O-ring looped vertically around each stick**
  is the contact and the spring (O-ring size from stick perimeter ≈ 56 mm → ID ≈ 17 mm, CS 2.0, *assumed*, to be test-fitted).
- **Lock:** 72-tooth face spline on the crown underside / floor top, crown biased **up** by a wave of printed flexure tabs or an
  O-ring. Push down = teeth engaged (locked); release = lift and turn back. (Boa-dial logic, but push-to-lock as the user asked.)

### 3.4 Numbers

| Quantity | Value | Note |
|---|---|---|
| Crown rotation for 3.5 mm stroke at R41 | β 6° → 47°, **β 8° → 35°**, β 10° → 28° | 6 sticks at 60° pitch leave room for 35° + 9° stick width |
| Ramp self-locking | β < 11.3° (μ 0.2) / 16.7° (μ 0.3) | **β = 8° self-locks with margin**; the spline is the positive backup against vibration |
| Crown torque, N_total 40 N | 0.57–0.75 N·m | NBR contact, comfortable by hand on a Ø86 knurl *(assumed)* |
| Crown torque, N_total 75 N | 1.1–1.4 N·m | |
| Crown torque, N_total 150 N | 2.2–2.8 N·m | PLA contact: too stiff for a nice feel |
| Lock step, z = 72 (5°) | **0.50 mm radial** per tooth, pitch 3.67 at R42 | z 36 would be 1.0 mm per tooth: too coarse |
| Radial stack at Ø74 open | 37 + 1.0 clearance + 3.0 stick + 0.3 + 1.6 crown wall = **R42.9** | **0.1 mm margin to R43.** Options: stick 2.5 radial, or OD Ø88 |

**Key coupling:** the clamp compliance must exceed one lock step. With 0.5 mm per tooth, the NBR tyre needs ≥ 0.5 mm of useful
squeeze, so the preload never falls between teeth. *This is exactly where the user's "deflecting sticks" idea earns its keep.*

### 3.5 Risks specific to option D

| Risk | Why | Mitigation |
|---|---|---|
| **Torque into the load cell** | If the user holds the *base* while turning the crown, ≈1 N·m goes cradle → live-end M4 joint / bayonet keys. A cradle left wound up against a key wall is a **friction shunt** on the weighing | Instruct "hold the tumbler, turn the crown" (closed loop, cradle sees no net torque); verify the bayonet has a hard rotational stop that is not in contact at rest; tare after clamping |
| Radial space | 0.1 mm margin | Stick 2.5 mm, or accept Ø88 |
| Drips in mechanism | Water into the T-slots and spline | Drain holes in the T-slot ends; the cup-floor drip path already exists (T5) |
| Part count | 1 crown + 6 sticks + 6 O-rings + spring | Still fewer parts than v4.2 (12 fingers + collar + ring) |
| Live mass on the 1 kg cell | Crown + sticks add mass; tumbler + water may approach the range | Check tumbler mass + 500 mL against the cell capacity *(not measured)* |

---

## 4. Does bending the sticks add holding power?

### 4.1 Physics
Pull-out resistance is friction, F = μ·N. Bending a stick only stores the N that the crown already applied, so **the
holding force is set by the crown, not by the bending**. Also, a *straight* stick pushed against a straight cylinder does not bend
in the middle: it lies flat and the load concentrates near its ends. To get mid-span bending the stick must be **pre-bowed
inwards** (contact first at mid-height, then the ends travel further and flatten the bow).

### 4.2 How strong a PLA bow spring can be
Pinned–pinned, centre load, L = 22 mm: P = 48EIδ/L³, σ = 6Ehδ/L².

| Section b × h, bow δ | P per stick | σ | 6 / 8 sticks |
|---|---|---|---|
| 6 × 1.0, δ 0.5 | 3.9 N | 21.7 MPa | 24 / 32 N |
| 6 × 1.0, δ 0.8 | 6.3 N | 34.7 MPa (too high, creeps) | 38 / 50 N |
| 8 × 1.2, δ 0.5 | 9.1 N | 26.0 MPa (borderline) | 55 / 73 N |

For comparison: a Ø2 steel rod at 15 N bends only 0.02 mm (rigid); a Ø1 rod bends 0.34 mm at 840 MPa (too highly stressed).
**Verdict:** a PLA bow alone gives ≈25–55 N total within a safe stress → enough only with NBR contact (needs 50 N). Use the bow
or the O-ring tyre as the **compliant stage** (≈0.5 mm), with the crown giving the force.

### 4.3 What the compliance *does* buy
1. **Creep tolerance:** a rigid PLA clamp on a stainless tumbler loses most of its preload when PLA relaxes. A 0.5 mm spring stage
   loses only a fraction.
2. **Lock quantisation:** bridges the 0.5 mm spline step (§3.4).
3. **Taper and ovality:** a 1.5° taper over 20 mm is 0.5 mm radial; rigid straight sticks would touch only at the top edge.

### 4.4 Where real extra holding power comes from: self-energising grip
If the contact element is a **strut or cam inclined so that an upward pull drags it tighter**, the pull-out force feeds back
into N (sprag clutch / cam cleat / finger-trap principle). Jamming condition: pressure angle from radial < atan μ →
**< 14° for PLA on steel (μ 0.25), < 31° for NBR (μ 0.6)**. Above that the grip slips; below it the grip is limited by the
strength of the parts, not by friction. Insertion (downward) unloads the cams, so the tumbler goes in easily. See option F.

---

## 5. Alternatives considered

| ID | Concept | Mechanism | Main problem / strength |
|---|---|---|---|
| A | **Concept E (baseline)** | Sleeve with 8 flex ribs, one print per tumbler OD | Proven path, simple; one size per print |
| B | v4.2 collet + threaded collar | 12 PLA fingers pushed in by a 20° cone | PLA finger root ≈52 MPa (H3/H4); a 3.5 mm stroke on floor-rooted fingers is 35–53 MPa |
| C | Blade iris | Camera diaphragm | Edge contact, unprintable blades, dirt traps (§3.1) |
| **D** | **Stick iris, ramp crown + push lock** | §3 | **User's idea, workable; tight radial space** |
| E | Stick iris, bowed PLA sticks only | §4.2 | Too little force with PLA contact |
| **F** | **Cam-cleat ring** | 4–6 spring-biased eccentric cams (NBR rim) on tangential pins; pulling up wedges them; crown twist lifts all cams to release | **Self-energising, passive fit to any D in range, no tightening torque**; more complex cams, drips around pivots |
| G | Cord (Boa-type) band | Cord through 8 shoes, reeled by a dial with a ratchet | 150 N needs only 24 N cord tension, 0.14 N·m, 0.58 turn of an R6 spool; capstan loss 1.4–1.9× even with both cord ends pulled; cord collects grime, needs COTS cord |
| H | 3 thumbscrew jaws | Radial screws + pads | Strong and simple, but 3 screws to turn: poor UX |
| I | Passive flexure "spider" | Curved PLA cantilever arms, auto-centre | ≈2 N per arm at a safe stress → fails the 20 N gate |

### 5.1 Scoring (engineering judgement, 1–5; gates: pull-out ≥ 20 N, printable in PLA)

| Criterion (weight) | A | B | D | F | G | H |
|---|---|---|---|---|---|---|
| Range 70–74 + taper (0.20) | 2 | 4 | 5 | 5 | 5 | 5 |
| Holding force margin (0.20) | 4 | 3 | 4 | 5 | 4 | 4 |
| FDM printability, part count (0.20) | 5 | 2 | 3 | 3 | 3 | 4 |
| User effort / feel (0.15) | 4 | 3 | 5 | 4 | 5 | 2 |
| Weighing safety (torque, shunts) (0.15) | 5 | 3 | 3 | 4 | 3 | 3 |
| Cleanability / drips (0.10) | 4 | 3 | 3 | 2 | 2 | 3 |
| **Weighted** | **3.95** | 3.00 | **3.90** | **4.00** | 3.80 | 3.65 |

C (blades) fails the printability gate; E and I fail the force gate. **A, D and F are effectively tied**; they differ in what they
optimise: A = schedule, D = the iris feel the user wants, F = holding force.

---

## 6. Recommendation
1. **Keep concept E** for the current prototype and the course milestones (no rework of what is printed).
2. **Develop option D as the "v5 adaptive grip"** because it gives the requested crown-and-lock UX with sane numbers:
   6 sticks, ramp β = 8° (self-locking), 72-tooth push lock, NBR tyres as the compliant stage, crown torque ≈0.6–1.1 N·m.
3. **If D's pull-out falls short, convert the sticks to cams (option F)** and keep the crown purely as the release. The lower
   cradle, crown and lock carry over.
4. Decide the radial-space question first: stick 2.5 mm radial (keeps Ø86) or Ø88 OD.

## 7. Proposed test before any CAD integration (mechanism coupon)
Print only the floor ring (with T-slots and spline), crown and 6 sticks, no electronics; ≈2 h *(estimate, not sliced)*.

| Test | Pass |
|---|---|
| Stroke: open at Ø74 + 1 mm, closes on a Ø70 gauge | Both ends of R2 |
| Crown torque at clamp (luggage scale on a lever) | ≤ 1.5 N·m |
| Pull-out with a hanging 2 kg mass / spring scale, Ø70 and Ø74 | ≥ 20 N |
| Lock holds after 50 tap-and-twist cycles | No slip of one tooth |
| Preload after 1 week (repeat pull-out) | ≥ 20 N (creep check) |
| μ of NBR and PLA on the real tumbler (incline or spring scale) | Replaces the assumed μ values |

## 8. Decisions needed (user)
- Pursue option D (crown iris) as v5, or option F (cam cleat), or stay with concept E only?
- Radial space: stick 2.5 mm or OD Ø88?
- Buy O-rings for the tyres together with O39 (6 × CS 2.0, ID ≈17, *assumed*)?

## 9. Not verified
- All friction coefficients, PLA properties and the O-ring size are assumed; no tumbler has been measured (T3).
- Hand-torque comfort (≈1–2 N·m on a Ø86 knurl) is assumed.
- Whether the v4.3E bayonet keys have a rotational hard stop that keeps crown torque out of the live-end joint is not checked in CAD.
- No CAD was built; the radial stack in §3.4 is arithmetic only.
