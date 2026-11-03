# System Specification — SmartBottle (CAD v4.3E concept E; v4.2 fallback)

**Owner:** systems-expert · **Baseline:** `docs/PROJECT_STATE.md` §2 (that file wins on any conflict) · **Updated:** 2026-11-03

---

## 1. Product concept

A hydration-monitor **base** for a commercial (COTS) tumbler. The tumbler is clamped in a floating cradle that
rests only on a straight-bar load cell. The user lifts tumbler and base together to drink; an IMU in the base
detects lift / set-down and gates weight readings to rest periods. Intake = weight before lift − weight after
set-down. Feedback is silent: a WS2812B light ring under a diffuser plus the phone app over BLE. There is no
haptic motor, no light sensor, no display and no buzzer.

| Item | Baseline |
|---|---|
| MCU | ESP32-C3 SuperMini (BLE, headers pre-soldered, ~12 mm tall) |
| Weighing | VLT-LCS002 1 kg straight-bar load cell + HX711 module (35 × 22 mm) |
| Motion / tilt | MPU-6050 (GY-521) on I²C, mounted in Part 4 (static base) |
| Feedback | WS2812B 24-LED ring (OD 86 / ID 71) under the Part 2 diffuser + phone app (BLE) |
| User input | One tactile button: short press = ring shows today's progress (~3 s); long press = tare |
| Removed | OLED display (dropped 2026-10-12, no exterior surface) · buzzer (not allowed, silent product) · ERM haptic motor and LDR (dropped 2026-10-17) |
| Power | TW102050 LiPo 1000 mAh (50 × 20 × 10) · TP4056 USB-C charger set to **500 mA** (R_PROG 2.4 kΩ) · 5 V 1 A Qi RX/TX set (coil ≈Ø40) · charging detected by the **VIN_DET** input (charger input present), not by battery voltage · LED-ring power switch **RING_EN** (GPIO21) |
| Runtime target | **≈8 days** per charge (option B, LED ring switched off between animations; decided 2026-10-19) |
| Daily goal / day reset | Goal **2000 mL default, adjustable from the app over BLE**; today's total resets at **local midnight from the BLE time sync**, with a 24 h-after-boot fallback while the clock is unset |
| Idle mode | ESP32-C3 **light sleep** (RAM kept, so tare and state survive); deep sleep is not used |
| CAD | SolidWorks 2025 driven by Python (current: `mechanical/scripts/build_smartbottle_v4_3E.py`, concept E; fallback `build_smartbottle_v4_2.py`). Onshape is no longer used. |
| Budget | ₩300,000 cap (see `procurement/bom_financial_schedule.md`) |

## 2. Requirements

Every requirement links to a verification case in `docs/verification_matrix.md`
(T = test, I = inspection, A = analysis).

| ID | Requirement | Value | Method | Case |
|---|---|---|---|---|
| R1 | Fluid contacts only the COTS tumbler | zero fluid contact with prints or electronics | I | TC-I01 |
| R2 | Fits common Korean tumblers | grips OD Ø70–74 mm (v4.3E: one sleeve per tumbler, ID rebuilt to the measured OD with `--tumbler-od`, sized with gauge rings Ø70.0–74.0, so R2 is met per tumbler; one-sleeve-fits-all stays open only if needed, O36. v4.2 fallback rigid-collet range ≈Ø70.3–73.6; the former ≈69.7 "TPU squeeze" value is void under the PLA-only rule; both ends are confirmed in TC-M07, see §3.1) | T | TC-M07 |
| R3 | Base envelope | OD ≤ Ø86 mm; height 72 mm at finger tips (collar 72.5 clamped) | I | TC-I01 |
| R4 | Static volume accuracy | ≤ ±3.0 mL absolute, 0–500 mL | T | TC-S01 |
| R5 | Intake-event accuracy | ≤ ±5.0 mL per event (decided 2026-10-17) | T + A | TC-S02, math §5 |
| R6 | No false intake events from handling, desk bumps or tilt > 3° | 0 false events | T | TC-K01 |
| R7 | Load cell survives overload and drop | no permanent zero shift > 1.0 g after 20 N push and 0.5 m drop | T | TC-M05 |
| R8 | Load cell protected when the assembly is lifted | bayonet lift-off gap 0.4 mm (±0.1 mm, assumed print tolerance); no zero shift > 1.0 g after 20 lifts by the tumbler | I + T | TC-M06 |
| R9 | Cradle floats freely | no binding: lateral push does not change a reading by > 1.0 g | T | TC-M01 |
| R10 | Silent product | no audible device fitted | I | TC-I01 |
| R11 | Safe charging temperature | LiPo surface ≤ 42 °C during a full charge at 500 mA, on USB-C and on Qi | T | TC-P01 |
| R12 | Weighing immune to radio and LED noise | reading noise ≤ ±1.0 g peak during BLE TX and LED-ring updates at the 150 mA cap | T | TC-E01 |
| R13 | Budget | total spend ≤ ₩300,000 incl. VAT | A | BOM |
| R14 | Charge current | 500 mA nominal in the constant-current phase; accept 450–550 mA (±10 %, assumed tolerance of R_PROG + TP4056 + meter) | T | TC-P02 |
| R15 | Button behaviour | short press (< 1.5 s) shows today's progress on the ring for ~3 s and never tares; long press (≥ 1.5 s) tares; no double action from contact bounce (thresholds from `firmware/architecture_fsm.md`, assumed until bench-tuned) | T | TC-U01 |
| R16 | State kept through idle | tare and today's total survive ≥ 10 light-sleep/wake cycles (zero within ±1.0 g) | T | TC-U01 |
| R17 | Intake counted across charging | weighing and tare blocked while VIN_DET is HIGH and for 120 s after unplugging; the pre-charge baseline is kept, so a drink taken while charging is logged within ±5.0 mL (R5) after the cool-down; no event logged while charging | T | TC-P03 |
| R18 | Battery runtime | ≈8 days per 1000 mAh charge: mean battery current ≤ 5.2 mA over the TC-P04 use profile (1000 mAh / 192 h; assumes the full nominal capacity is usable) | T + A | TC-P04 |
| R19 | Daily goal and day reset | goal 2000 mL by default, changed over BLE and kept after reboot; today's total resets at local midnight after a BLE time sync, else 24 h after boot | T | TC-U02 |
| R20 | PLA parts stay below softening | every PLA surface within 3 mm of a heat source (Qi RX PCB and coil, TP4056, D1/D2) ≤ 50 °C during a full 500 mA Qi charge in the closed base; collet fingers ≤ 50 °C during a 60 min hot fill (90 °C water); margin ≥ 5 K to the PLA glass transition ≈55–60 °C (*assumed* generic value, not from the lab spool's datasheet) | T | TC-P01, TC-M08 |

## 3. Mechanical architecture (authoritative source: `mechanical/v4_design_review.md` §13 for v4.3E, §11 for v4.2)

**Current CAD is v4.3E concept E** (2026-10-28): the v4.2 lower half (Parts 2, 4, 5, keys, skirt, stops) is unchanged;
the collet, clamp collar 1B, grip ring 1C and floor tray 1D are replaced by a rigid PLA cup (bore Ø79, wall 3.5)
and a swappable crush-rib sleeve (8 ribs, 0.25 mm interference, twist-lock lugs, default ID Ø72.0). Assembly:
0 interferences, gaps 0.350 / 0.400 / 1.000 / 1.000, height 72.0 mm. Rows marked *(v4.2)* describe the fallback only.

| Item | Value |
|---|---|
| Outer diameter | Ø86 mm |
| Part 5 Baseplate height | 14 mm (sized for the TW102050 battery) |
| Grip (v4.3E) | Crush-rib PLA sleeve in the rigid cup, ID set per tumbler OD; pull-out ≥ 20 N to be confirmed on the fit test (O41) |
| Grip *(v4.2)* | Adjustable collet: 12 fingers × 1.8 mm × 20 mm, 20° cone, RH thread P3; grip ring (Part 1C, v4.2 geometry ID 74 / OD 77.2 × 3) in a 0.6 mm finger-tip groove + floor tray (Part 1D, Ø75.8 × 5), both **PLA replacement pending (mechanical proposal)**; rigid-collet range ≈Ø70.3–73.6 |
| Lift-off stop | Bayonet keys on the cradle in Part 4 keyways, **0.4 mm** up-gap (0.400 measured in the v4.2 assembly; retune after the load-cell deflection is measured, O8) |
| Load cell | VLT-LCS002, 80 × 12.7 × 12.7 mm; fixed end **1× M5** (wall window), live end **2× M4** (U-notch) |
| Overload stop | 0.35 mm gap under the live end |
| Cradle skirt radial gap | ≈1.0 mm (skirt ID Ø81 vs Part 4 wall Ø79, read from the v4 build script) |
| Base screws | 4× M3×16 from below into Part 4 press-in inserts (PCD Ø59.1) |
| Materials | **All printed parts PLA** (user decision 2026-10-26: no ASA, no TPU), printed on the lab PLA machines (X1C No.03–10, H2S No.11–13). Parts 1C, 1D and 5F were TPU in v4.2: PLA replacement pending (mechanical proposal) |
| Parts (v4.3E) | 1 Cradle (cup) · 1S Sleeve · gauge rings Ø70.0–74.0 · 2 Diffuser ring · 4 Mid-chassis · 5 Baseplate · 5F foot element (O39) |
| Parts *(v4.2)* | 1 Cradle · 1B Clamp collar · 1C Grip ring · 1D Floor tray · 2 Diffuser ring · 4 Mid-chassis · 5 Baseplate · 5F Foot ring (1C, 1D, 5F: PLA replacement pending) |
| Load-cell screws | M4×10 ×2 / M5×10 ×1 planned; under review: M3-only study (`mechanical/proposals/m3_only_fixings.md`) |

**Load path (v4.3E):** fluid + tumbler → sleeve → cup (Part 1, PLA) → 2× M4 → load-cell live end →
flexure → load-cell fixed end → 1× M5 + wall window → Part 4 → 4× M3 → Part 5 → desk.
On lift, the bayonet keys carry the base weight so the load cell stays out of tension.

### 3.1 PLA-only rule (2026-10-26): effect on requirements

| Req. / case | What changes with PLA instead of ASA/TPU | Handling |
|---|---|---|
| R2 / TC-M07 | No TPU squeeze or TPU friction at the grip ring: the ≈69.7 mm low end is void, and holding force relies on finger preload and PLA-on-tumbler friction. PLA fingers at full travel (Ø70): root stress ≈52 MPa vs ≈30–40 MPa PLA interlayer strength (*assumed*, `mechanical/custom_parts_dfm.md` §PLA fallback), so the Ø70 end is at risk | TC-M07 runs on the PLA parts with the collar tightened snug only; adds a crack/whitening check at Ø70. O36 decides R2 |
| R6 / TC-K01 | The TPU foot ring (5F) gave desk friction and some damping; a PLA ring slides more easily and transmits taps | TC-K01 unchanged; record slides and taps separately |
| R7 / TC-M05 | PLA is more brittle than ASA in impact | Inspect fingers, bayonet keys and screw bosses for cracks after the drops |
| R11, R20 / TC-P01 | Qi RX, TP4056 and D1 heat sit next to PLA Part 5 (glass transition ≈55–60 °C, *assumed*); ASA would have had more margin, but ASA was planned only for the cradle and collar, so the base risk is unchanged | TC-P01 also logs PLA surfaces near heat sources (R20) |
| R20 / TC-M08 | PLA fingers now touch the tumbler wall. Hot drinks matter if the tumbler is not vacuum-insulated (assumed: double-wall tumbler, outer wall near ambient) | New TC-M08 hot-fill check |
| Math §4 | PLA creep in the load path shows as slow zero drift and grows near the glass transition | Covered by the slow-drift rule; see `mathematical_models.md` §4 |

**Passive-cradle rule:** no wires or electronics cross the weighing junction. The only electrical item on the
floating side is the load cell's live end; its four wires leave from the fixed end.

## 4. Electrical architecture (detail: `electronics/schematics.md`)

- **Pin map: rev B, defined only in `docs/interfaces.md` §2** (mirrors `electronics/schematics.md` §1). It is not
  repeated here, to avoid a second copy going stale.
- I²C carries the MPU-6050 only. WS2812B DIN through a 330 Ω series resistor, **no level shifter**: the ring runs
  from VBAT, so 3.3 V logic meets V_IH. Ring current capped at 150 mA (`interfaces.md` §3).
- No ERM, LDR, buzzer or OLED. Strapping pins 2, 8, 9 stay unconnected.
- Charging: USB-C (TP4056) or Qi RX feeding the TP4056 input; charge current 500 mA (R_PROG 2.4 kΩ). Charging is
  detected by VIN_DET HIGH (charger input present). Weighing and tare are blocked while charging and for a 120 s
  cool-down; the pre-charge baseline is kept, so intake during charging is counted afterwards (R17).
- BLE radio on only in windows: while charging (+120 s), 120 s after boot or a short press, and while an app is
  connected (≤ 5 min on battery). Protocol: `firmware/ble_protocol.md`.
- Idle: light sleep; wake on the MPU-6050 motion interrupt or the button.

## 5. User interface

| Input / event | Output |
|---|---|
| Short press | Ring shows today's progress toward the daily goal (2000 mL default, set in the app) for ~3 s, then off; opens a 120 s BLE window |
| Long press | Tare (only at rest and not charging), confirmed by a short white flash |
| Drink logged | 600 ms green flash on the ring; event sent to the app over BLE |
| Charging / low battery | Ring off while charging; low-battery cue per firmware |

The app holds history and settings; the base works stand-alone and syncs when connected.

## 6. Open items that affect this specification

See `docs/PROJECT_STATE.md` §5: O1 Qi RX PCB pocket, O2 HX711 seat, O4 single-M5 stiffness, O5 insert hole size,
O8 stop gaps to retune after the deflection test, O13 TP4056 power path, O30 print tests (TPU tests void; PLA
replacements for 1C/1D/5F pending), O35 BLE heap leak and VIN_DET threshold, O36 grip range (R2), O38 missing parts.

## 7. Document map

| Topic | File |
|---|---|
| Measurement math, error budget | `docs/mathematical_models.md` |
| Verification cases | `docs/verification_matrix.md` |
| Stage plan | `docs/project_development_roadmap.md` |
| CAD v4.3E (current) | `mechanical/v4_design_review.md` §13, `mechanical/scripts/build_smartbottle_v4_3E.py`, exports `mechanical/cad_models/exports/v4.3E/` |
| CAD v4.2 (fallback) | `mechanical/v4_design_review.md` §11, `mechanical/scripts/build_smartbottle_v4_2.py` |
| Electronics | `electronics/schematics.md`, `electronics/components_datasheets.md` |
| Firmware | `firmware/architecture_fsm.md`, `firmware/src/SmartBottle/SmartBottle.ino` |
| BOM and budget | `procurement/bom_financial_schedule.md` |
