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
| Power | TW102050 LiPo 1000 mAh (50 × 20 × 10) · TP4056 USB-C charger at its **stock 1 A** (R_PROG 1.2 kΩ, decided 2026-11-03; ≈1.3 h full charge; charger ≥ 5 V 2 A) · **Tier 0 "rev Z"** (zero purchase): system runs from TP4056 OUT, no power path, no ring switch (GPIO21 reserved), **USB-C charging only** · charging detected by the **VIN_DET** input (charger input present, kit-resistor divider), not by battery voltage · Qi 5 V 1 A set, rev C power path and RING_EN ring switch are **Tier 2** (`docs/interfaces.md` §3) |
| Runtime target | Tier 0/1: **measured and reported, target ≥ 1 day** (ring always powered, quiescent ≈12–24 mA *assumed*, so ≈1–3 days). Tier 2: **≈8 days** with the RING_EN ring switch (option B, 2026-10-19) |
| Daily goal / day reset | Goal **2000 mL default**; today's total resets 24 h after boot (Tier 1, total kept in NVS). Goal written over BLE and reset at **local midnight from a BLE time sync** are Tier 1 via nRF Connect (no custom app) |
| Idle mode | ESP32-C3 **light sleep** (RAM kept, so tare and state survive), Tier 1; the Tier 0 `SMARTBOTTLE_MVF` build runs with sleep and BLE off. Deep sleep is not used |
| Build tiers | **Tier 0 (MVP) by 2026-12-01**, Tier 1 if time, Tier 2 stretch (`docs/PROJECT_STATE.md` §2.5). Each requirement below carries its tier |
| CAD | SolidWorks 2025 driven by Python (current: `mechanical/scripts/build_smartbottle_v4_3E.py`, concept E; fallback `build_smartbottle_v4_2.py`). Onshape is no longer used. |
| Budget | ₩300,000 cap (see `procurement/bom_financial_schedule.md`) |

## 2. Requirements

Every requirement links to a verification case in `docs/verification_matrix.md`
(T = test, I = inspection, A = analysis). **Tier** = the build tier that must meet it (`PROJECT_STATE.md` §2.5):
0 = MVP by 2026-12-01, 1 = if time, 2 = stretch. Relaxed for Tier 0 on 2026-11-03 (user): R18 (measure and report,
≥ 1 day), Qi parts of R11/R17/R20 (→ Tier 2), R2 (real tumbler in its sleeve), R7 drop (last/optional), R20 hot fill
(simplified).

| ID | Requirement | Value | Method | Case | Tier |
|---|---|---|---|---|---|
| R1 | Fluid contacts only the COTS tumbler | zero fluid contact with prints or electronics | I | TC-I01 | 0 |
| R2 | Holds the user's tumbler | the real tumbler in its sleeve (ID rebuilt to the measured OD with `--tumbler-od`, sized with the Ø70.0–74.0 gauge rings): no slip > 1 mm under a 20 N axial pull, twist-lock holds (O41). The Ø70–74 range is covered by rebuilding the sleeve; one sleeve for all tumblers is not required (O36 closed) | T | TC-M07 | 1 |
| R3 | Base envelope | OD ≤ Ø86 mm; height = current CAD height ± 0.5 mm (v4.3E: 72.0 mm; Part 5 may grow if O44 decides so, then this value follows the CAD) | I | TC-I01 | 0 |
| R4 | Static volume accuracy | ≤ ±3.0 mL absolute, 0–500 mL | T | TC-S01 | 0 |
| R5 | Intake-event accuracy | ≤ ±5.0 mL per event (decided 2026-10-17) | T + A | TC-S02, math §5 | 1 |
| R6 | No false intake events from handling, desk bumps or tilt > 3° | 0 false events | T | TC-K01 | 1 |
| R7 | Load cell survives overload (and drop) | no permanent zero shift > 1.0 g after a 20 N push; the 0.5 m drop is run last and is optional (only one prototype) | T | TC-M05 | 1 |
| R8 | Load cell protected when the assembly is lifted | bayonet lift-off gap 0.4 mm (±0.1 mm, assumed print tolerance); no zero shift > 1.0 g after 20 lifts by the tumbler | I + T | TC-M06 | 0 |
| R9 | Cradle floats freely | no binding: lateral push does not change a reading by > 1.0 g | T | TC-M01 | 0 |
| R10 | Silent product | no audible device fitted | I | TC-I01 | 0 |
| R11 | Safe charging temperature | LiPo surface ≤ 42 °C throughout a full 1 A charge on USB-C (Tier 0; first charge supervised, stopped at ≥ 42 °C). Same limit on Qi: Tier 2 | T | TC-P01 | 0 (Qi: 2) |
| R12 | Weighing immune to radio and LED noise | reading noise ≤ ±1.0 g peak during BLE TX and LED-ring updates at the 150 mA cap | T | TC-E01 | 1 |
| R13 | Budget | total spend ≤ ₩300,000 incl. VAT | A | BOM | 0 |
| R14 | Charge current | constant-current phase ≤ 1.1 A on USB-C (1.1C upper safety limit for the 1000 mAh cell; nominal 1.0 A with the stock R_PROG 1.2 kΩ); the measured value is recorded | T | TC-P02 | 0 |
| R15 | Button behaviour | short press (< 1.5 s) shows today's progress on the ring for ~3 s and never tares; long press (≥ 1.5 s) tares; no double action from contact bounce (thresholds from `firmware/architecture_fsm.md`, assumed until bench-tuned) | T | TC-U01 (a–c) | 0 |
| R16 | State kept through idle | tare and today's total survive ≥ 10 light-sleep/wake cycles (zero within ±1.0 g) | T | TC-U01 (d) | 1 |
| R17 | Intake counted across charging | weighing and tare blocked while VIN_DET is HIGH and through the cool-down after unplugging (≥ 120 s; firmware may extend it until the reading is stable, max 20 min *assumed*, O43); the pre-charge baseline is kept, so a drink taken while charging is logged within ±5.0 mL (R5) after the cool-down; no event logged while charging. USB-C: Tier 1; Qi: Tier 2 | T | TC-P03 | 1 (Qi: 2) |
| R18 | Battery runtime | **measured and reported**; target ≥ 1 day from a full charge, i.e. mean battery current ≤ 41.7 mA over the TC-P04 use profile (1000 mAh / 24 h; assumes the full nominal capacity is usable). Tier 2 target with the ring switch: ≈8 days, mean ≤ 5.2 mA (1000 mAh / 192 h) | T + A | TC-P04 | 1 (8 days: 2) |
| R19 | Daily goal and day reset | goal 2000 mL by default, changed over BLE (nRF Connect) and kept after reboot; today's total resets at local midnight after a BLE time sync, else 24 h after boot | T | TC-U02 | 1 |
| R20 | PLA parts stay below softening | every PLA surface within 3 mm of a heat source (TP4056, D1/D2 when fitted; Qi RX PCB and coil in Tier 2) ≤ 50 °C during a full 1 A USB-C charge in the closed base (Tier 0; Qi charge: Tier 2); sleeve inner surface ≤ 50 °C during a 30 min hot fill with 90 °C water (simplified TC-M08, Tier 1); margin ≥ 5 K to the PLA glass transition ≈55–60 °C (*assumed* generic value, not from the lab spool's datasheet) | T | TC-P01, TC-M08 | 0 (Qi: 2; hot fill: 1) |

## 3. Mechanical architecture (authoritative source: `mechanical/v4_design_review.md` §13 for v4.3E, §11 for v4.2)

**Current CAD is v4.3E concept E** (2026-10-28): the v4.2 lower half (Parts 2, 4, 5, keys, skirt, stops) is unchanged;
the collet, clamp collar 1B, grip ring 1C and floor tray 1D are replaced by a rigid PLA cup (bore Ø79, wall 3.5)
and a swappable crush-rib sleeve (8 ribs, 0.25 mm interference, twist-lock lugs, default ID Ø72.0). Assembly:
0 interferences, gaps 0.350 / 0.400 / 1.000 / 1.000, height 72.0 mm. Rows marked *(v4.2)* describe the fallback only.
**CAD is not frozen** (2026-11-03): the sleeve lock is still being iterated, and the next CAD round covers the
12 × 12 tare-switch pocket (O37), the wiring fit (O44), O18 thermal layout and O1 only if Qi (Tier 2) is built.

| Item | Value |
|---|---|
| Outer diameter | Ø86 mm |
| Part 5 Baseplate height | 14 mm (sized for the TW102050 battery) |
| Grip (v4.3E) | Crush-rib PLA sleeve in the rigid cup, ID set per tumbler OD; pull-out ≥ 20 N to be confirmed on the fit test (O41) |
| Grip *(v4.2 fallback)* | Adjustable PLA collet: 12 fingers × 1.8 mm × 20 mm, 20° cone, RH thread P3; rigid-collet range ≈Ø70.3–73.6. Not built unless concept E fails (O41) |
| Lift-off stop | Bayonet keys on the cradle in Part 4 keyways, **0.4 mm** up-gap (0.400 measured in the v4.2 assembly; retune after the load-cell deflection is measured, O8) |
| Load cell | VLT-LCS002, 80 × 12.7 × 12.7 mm; fixed end **1× M5** (wall window), live end **2× M4** (U-notch) |
| Overload stop | 0.35 mm gap under the live end |
| Cradle skirt radial gap | ≈1.0 mm (skirt ID Ø81 vs Part 4 wall Ø79, read from the v4 build script) |
| Base screws | 4× M3×16 from below into Part 4 press-in inserts (PCD Ø59.1) |
| Materials | **All printed parts PLA** (user decision 2026-10-26: no ASA, no TPU), printed on the lab PLA machines (X1C No.03–10, H2S No.11–13). v4.3E uses no TPU parts (1B/1C/1D not used) |
| Parts (v4.3E) | 1 Cradle (cup) · 1S Sleeve · gauge rings Ø70.0–74.0 · 2 Diffuser ring · 4 Mid-chassis · 5 Baseplate · 5F foot element (PLA part or self-adhesive feet, O39 open) |
| Parts *(v4.2 fallback)* | 1 Cradle (collet) · 1B Clamp collar · 2 · 4 · 5 · 5F (grip element per O39 only if the fallback is built) |
| Tare switch | Lab-kit 12 × 12 mm tactile switch; Part 5 pocket enlarged in the next CAD round (O37) |
| Load-cell screws | **M4×10 ×2 (live end) / M5×10 ×1 (fixed end), in hand** (O40 closed 2026-11-03); threads still to be confirmed at bench step B0 |

**Load path (v4.3E):** fluid + tumbler → sleeve → cup (Part 1, PLA) → 2× M4 → load-cell live end →
flexure → load-cell fixed end → 1× M5 + wall window → Part 4 → 4× M3 → Part 5 → desk.
On lift, the bayonet keys carry the base weight so the load cell stays out of tension.

### 3.1 PLA-only rule (2026-10-26): effect on requirements

| Req. / case | What changes with PLA instead of ASA/TPU | Handling |
|---|---|---|
| R2 / TC-M07 | Holding force of the v4.3E sleeve comes from crush-rib preload (0.25 mm interference) and PLA-on-tumbler friction; PLA creep can relax the preload over time. (The PLA collet finger-root risk, ≈52 MPa vs ≈30–40 MPa *assumed*, applies only to the v4.2 fallback and is why concept E was chosen) | TC-M07: 20 N pull on the real tumbler in its sleeve, repeated after the hot fill (TC-M08) |
| R6 / TC-K01 | No TPU foot ring: a PLA foot element or hard feet slide more easily and transmit taps | TC-K01 unchanged; record slides and taps separately |
| R7 / TC-M05 | PLA is brittle in impact | Inspect the cup, sleeve lugs, bayonet keys and screw bosses for cracks; the drop is run last and is optional |
| R11, R20 / TC-P01 | At 1 A the TP4056 dissipates ≈0.8–1.45 W on USB-C (`interfaces.md` §3) next to PLA Part 5 (glass transition ≈55–60 °C, *assumed*) | TC-P01 logs PLA surfaces near the TP4056 in the closed base on USB-C (Tier 0); the Qi run is Tier 2 |
| R20 / TC-M08 | The PLA sleeve touches the tumbler wall. Hot drinks matter only if the tumbler is not vacuum-insulated (assumed: double-wall tumbler, outer wall near ambient) | Simplified TC-M08: 30 min, temperature + zero shift + pull |
| Math §4 | PLA creep in the load path shows as slow zero drift and grows near the glass transition | Covered by the slow-drift rule; see `mathematical_models.md` §4 |

**Passive-cradle rule:** no wires or electronics cross the weighing junction. The only electrical item on the
floating side is the load cell's live end; its four wires leave from the fixed end.

## 4. Electrical architecture (detail: `electronics/schematics.md`)

- **Pin map: rev B, defined only in `docs/interfaces.md` §2** (mirrors `electronics/schematics.md` §1). It is not
  repeated here, to avoid a second copy going stale.
- I²C carries the MPU-6050 only. WS2812B DIN through a 330 Ω series resistor, **no level shifter**: the ring runs
  from VBAT, so 3.3 V logic meets V_IH. Ring current capped at 150 mA (`interfaces.md` §3).
- No ERM, LDR, buzzer or OLED. Strapping pins 2, 8, 9 stay unconnected.
- **Power, Tier 0 "rev Z"** (`interfaces.md` §3): SYS = TP4056 OUT = VBAT (≤ 4.2 V), no power path, no ring
  switch; the ring stays powered and the firmware sends all-off. System load ≤ 50 mA while charging (ring off,
  HX711 powered down) so the TP4056 can terminate. Flash only with the battery unplugged (O14).
- Charging: **USB-C only** (TP4056 stock 1 A, R_PROG 1.2 kΩ; ≈1.3 h; use a charger ≥ 5 V 2 A, a laptop port may
  not supply 1 A). Qi RX feeding the TP4056 input is Tier 2: at 1 A the 5 V 1 A Qi RX would be overloaded (≈1.1 A).
  Charging is detected by VIN_DET HIGH (charger input present). Weighing and tare are blocked while charging and
  through the cool-down; the pre-charge baseline is kept, so intake during charging is counted afterwards (R17).
- BLE (Tier 1, nRF Connect, no custom app): radio on only in windows: while charging (+120 s), 120 s after boot or a
  short press, and while a phone is connected (≤ 5 min on battery). Protocol: `firmware/ble_protocol.md`.
- Idle (Tier 1): light sleep; wake on the MPU-6050 motion interrupt or the button. The Tier 0 MVF build does not sleep.

## 5. User interface

| Input / event | Output |
|---|---|
| Short press | Ring shows today's progress toward the daily goal (2000 mL default, set in the app) for ~3 s, then off; opens a 120 s BLE window |
| Long press | Tare (only at rest and not charging), confirmed by a short white flash |
| Drink logged | 600 ms green flash on the ring; event in the serial log (Tier 0) and sent over BLE (Tier 1, nRF Connect) |
| Charging / low battery | Ring off while charging; low-battery cue per firmware |

Tier 0/1 have no custom app: the serial log (Tier 0) and nRF Connect (Tier 1) show events and settings. A custom
app is Tier 2. The base works stand-alone.

## 6. Open items that affect this specification

See `docs/PROJECT_STATE.md` §5: O2 HX711 seat, O4 single-M5 stiffness, O5 insert hole size, O8 stop gaps to
retune after the deflection test, O14 USB/battery safety, O35 BLE heap leak and VIN_DET threshold, O37 tare-switch
pocket, O41 sleeve fit, O43 1 A charging follow-ups, O44 wiring fit in the base, O45 print-day results.
Tier 2 only: O1 Qi RX pocket, O13 power path, O42 rev D.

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
