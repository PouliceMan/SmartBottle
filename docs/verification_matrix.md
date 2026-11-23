# Verification Matrix

**Owner:** systems-expert · **Updated:** 2026-11-03 · Requirements R1–R20 are defined in
`docs/system_specification.md` §2. Thresholds are for CAD **v4.3E concept E** (v4.2 lower half +
rigid cup + swappable sleeve) with **all printed parts in PLA**, Tier 0 **"rev Z"** power (no power path, no ring
switch) and **USB-C charging at the TP4056's stock 1 A** (decided 2026-11-03). The v4.2 collet is only a fallback
and has no test case of its own. No test case has a recorded result yet.

**Tiers** (`docs/PROJECT_STATE.md` §2.5): **0** = needed for the Tier 0 prototype by **2026-12-01**; **1** = if
time; **2** = stretch. A case marked "0 (Qi: 2)" runs its USB-C part in Tier 0 and its Qi part only in Tier 2.

## 1. Summary

| Case | Title | Requirement | Pass criterion | Tier | Status |
|---|---|---|---|---|---|
| TC-I01 | Design inspection | R1, R3, R10 | checklist §2.1 all "yes" | 0 | Pending |
| TC-M01 | Cradle floats freely | R9 | lateral 2.5 N push changes a 100 g check reading by ≤ 1.0 g | 0 | Pending |
| TC-M06 | Lift-off (bayonet) stop | R8 | key gap 0.4 ± 0.1 mm; zero shift ≤ 1.0 g after 20 lifts by the tumbler | 0 | Pending |
| TC-S01 | Static linearity | R4 | ≤ ±3.0 mL, 0–500 mL, 3 cycles | 0 | Pending |
| TC-P01 | Charging temperature | R11, R20 | LiPo ≤ 42 °C over a full 1 A USB-C charge (stop at ≥ 42 °C); PLA surfaces within 3 mm of heat sources ≤ 50 °C in the closed base; zero-recovery time logged | 0 (Qi: 2) | Pending |
| TC-P02 | Charge current | R14 | CC-phase current ≤ 1.1 A on USB-C, value recorded | 0 | Pending |
| TC-U01 | Button and idle state | R15, R16 | (a–c) 20/20 short presses show progress, 0 tares; 10/10 long presses tare; (d) tare kept over 10 sleep/wake cycles | 0 (d: 1) | Pending |
| TC-M07 | Tumbler held in its sleeve | R2 | real tumbler: no slip > 1 mm under 20 N axial pull; twist-lock holds; no cracks | 1 | Pending |
| TC-M05 | Overload (and drop) | R7 | zero shift ≤ 1.0 g after a 20 N push; drop 3 × 0.5 m optional, run last | 1 | Pending |
| TC-M08 | Hot-fill check (simplified) | R20 | sleeve surface ≤ 50 °C over 30 min with 90 °C water; no slip under 20 N; zero shift ≤ 1.0 g after cooling | 1 | Pending |
| TC-S02 | Slosh and tilt | R5 | every event error ≤ ±5.0 mL (R5); design target ≤ ±2.0 mL level, ≤ ±1.5 mL extra at ≤ 3°; > 3° rejected | 1 | Pending |
| TC-K01 | No false events | R6 | 0 false events in the disturbance protocol | 1 | Pending |
| TC-E01 | Noise immunity | R12 | ≤ ±1.0 g peak during BLE TX and LED-ring updates, no resets | 1 | Pending |
| TC-P03 | Intake across charging | R17 | 0 events while charging; drink taken on the charger logged within ±5.0 mL after the cool-down, 5/5 runs on USB-C | 1 (Qi: 2) | Pending |
| TC-P04 | Battery runtime | R18 | runtime measured and reported; ≥ 1 day (mean ≤ 41.7 mA); Tier 2: ≈8 days (≤ 5.2 mA) | 1 (8 days: 2) | Pending |
| TC-U02 | Daily goal and day reset | R19 | default 2000 mL; BLE-written goal kept after reboot; total resets at local midnight (synced) and 24 h after boot (unsynced) | 1 | Pending |

**Tier 0 set** (matches `PROJECT_STATE.md` §2.5): TC-I01, TC-M01, TC-M06, TC-S01, TC-P01 (USB-C), TC-P02, TC-U01 (a–c).

## 2. Procedures

### 2.1 TC-I01 — Design inspection (Tier 0)
- **Equipment:** assembled unit, caliper, current CAD assembly (v4.3E).
- **Checklist:** (a) water touches only the COTS tumbler; (b) OD ≤ 86 mm and height = CAD height ± 0.5 mm (v4.3E:
  72.0 mm, R3); (c) no buzzer or other audible device fitted; (d) no wire crosses from the static base to the cradle.
- **Pass:** all four "yes".

### 2.2 TC-M01 — Cradle floats freely (Tier 0; skirt gap ≈1.0 mm)
- **Equipment:** 100 g check mass, force gauge (±0.1 N) or a calibrated spring/kitchen-scale push, serial log of
  the calibrated reading.
- **Procedure:** seat an empty tumbler, tare, place the 100 g mass. Push the tumbler rim sideways with 2.5 N
  at 0°, 90°, 180°, 270°; record the reading during the push and after release.
- **Pass:** every reading within ±1.0 g of 100 g during the push, and within ±0.5 g after release
  (a binding skirt or key would carry load and shift the reading). A feeler gauge is not used: the skirt hides the gap.

### 2.3 TC-M06 — Lift-off stop (Tier 0; 0.4 mm gap)
- **Equipment:** feeler gauges 0.30 / 0.40 / 0.50 mm, 500 mL water in the tumbler, serial log.
- **Procedure:** (a) before closing the base, with the cradle on the load cell and no tumbler, check the
  up-gap between each bayonet key and its keyway leg: 0.30 mm must enter, 0.50 mm must not.
  (b) Record the zero offset; lift the full unit 20 × by the tumbler only (the keys must carry the base); set it
  down each time and log the rest reading.
- **Pass:** gap 0.4 ± 0.1 mm at both keys; final zero shift ≤ 1.0 g; no visible gap change at the keys after
  the 20 lifts. CAD v4.3E has 0.400 mm in the assembly; retune after the load-cell deflection test (O8).

### 2.4 TC-S01 — Static linearity (Tier 0)
- **Equipment:** kitchen or lab scale (±0.1 g) to weigh water, 20 ± 2 °C water, serial log.
- **Procedure:** tare with the empty tumbler; add water in 100 g steps to 500 g and remove it again; 3 cycles.
- **Pass:** |reported − reference| ≤ 3.0 mL at every step.

### 2.5 TC-P01 — Charging temperature at 1 A (Tier 0 on USB-C; Qi run Tier 2)
- **Equipment:** TP4056 module at its stock R_PROG 1.2 kΩ (1 A), USB-C charger rated ≥ 5 V 2 A (a laptop port may
  not deliver 1 A), multimeter with thermocouple probe(s) (IR is unreliable on glossy PLA) on the LiPo surface,
  the TP4056 IC and the PLA surfaces closest to the TP4056 (and D1/D2 if fitted), timer, serial log of the zero,
  a non-flammable surface (ceramic tile or metal tray).
- **Safety (applies to every run):** the charge is **supervised from start to finish**, never left unattended.
  **Stop rule:** unplug immediately if the LiPo surface reaches **≥ 42 °C**, the cell swells, smells or hisses.
  Never connect SuperMini USB and the battery together until bench step B0.6 is done (O14). Fallback if the stop
  rule trips: limit the input to 0.5 A (bench supply) or swap R_PROG to 2.4 kΩ (PROJECT_STATE, 2026-11-03).
- **Procedure:** discharge the TW102050 (1000 mAh) to 3.4–3.6 V; charge until the TP4056 shows "full" (≈1.3 h
  expected); log temperatures every 5 min (every 2 min during the first 20 min, when the TP4056 dissipation peaks at
  ≈1.45 W). **Run 1 (first charge):** open air on the bench. **Run 2:** in the closed base on USB-C, weighing
  locked. After run 2, log the zero every 30 s from unplugging until it is stable within ±0.3 g for 2 min
  (**zero-recovery time**, sets the firmware cool-down, O43). **Run 3 (Tier 2 only):** closed base on the Qi pad.
- **Pass:** LiPo surface ≤ 42 °C throughout every run (R11). In the closed-base runs, every logged PLA surface
  ≤ 50 °C (R20; margin ≥ 5 K to the PLA glass transition ≈55–60 °C, *assumed* generic). After the run, check the
  Part 5 pockets for softening or warping. Record the TP4056 IC temperature and the zero-recovery time (inputs to
  `mathematical_models.md` §4 and to O18).

### 2.6 TC-P02 — Charge current (Tier 0)
- **Equipment:** multimeter on the 10 A range in series with the battery (+) lead, USB-C charger ≥ 5 V 2 A,
  battery at 3.5–3.9 V (constant-current phase).
- **Procedure:** start the charge; read the current after 60 s and after 10 min. Do not desolder R_PROG
  (no 0603 rework, PROJECT_STATE §2.3); its value is the module's stock 1.2 kΩ.
- **Pass:** ≤ 1.1 A (1.1C upper safety limit). Record the value: ≈1.0 A is expected; a value well below
  (< 0.8 A) means a weak supply, cable drop or TP4056 thermal regulation, so note the supply and the IC temperature.

### 2.7 TC-U01 — Button and idle state (Tier 0 for a–c; d is Tier 1)
- **Equipment:** assembled electronics (bench is enough), lab-kit 12 × 12 mm switch, serial log of button events and
  weight, stopwatch.
- **Procedure:** (a) 20 short presses (≈0.3 s) at random intervals; (b) 10 long presses (≈2 s) with a 100 g mass
  on and off; (c) 5 fast double taps; (d) Tier 1 only: tare, wait for idle (light sleep) and wake by motion, 10 cycles.
- **Pass:** (a) ring shows today's progress for 3 ± 0.5 s every time and no tare is logged; (b) 10/10 tares,
  each confirmed by the white flash; (c) no long-press action and no more than 2 short-press events per double
  tap (debounce works); (d) zero reading within ±1.0 g and today's total unchanged after every wake.

### 2.8 TC-M07 — Tumbler held in its sleeve (Tier 1)
- **Equipment:** the real tumbler (OD measured at 25–29 mm above its base), the sleeve rebuilt to that OD from the
  gauge-ring result, force gauge or a 2.04 kg mass on a string (20 N).
- **Procedure:** seat the sleeve in the cup and engage the twist-lock; push the tumbler in; pull it up 20 N
  axially for 10 s; remove and reinsert 5 times; repeat the pull.
- **Pass:** no slip > 1 mm; the sleeve does not rotate out of the twist-lock; insertion by hand without tools; no
  crack or stress-whitening at the ribs or lugs (O41). The v4.2 collet criteria are not tested unless the
  fallback is built.

### 2.9 TC-M05 — Overload stop (0.35 mm) and optional drop (Tier 1)
- **Equipment:** 2.04 kg mass or force gauge (20 N), wooden platen, 250 g check mass.
- **Procedure:** record zero and the 250 g reading. Press 20 N on the tumbler rim for 30 s (the stop must
  take the load); repeat the readings. **Optional, run last** (only one prototype): drop the assembled unit with
  250 mL water 3 × from 0.5 m, flat on the base, and repeat the readings.
- **Pass:** no visible damage; zero shift ≤ 1.0 g; 250 g reading within ±1.0 g of the start value. Inspect the
  cup, sleeve lugs, bayonet keys and screw bosses for cracks or whitening (PLA is brittle).

### 2.10 TC-M08 — Hot-fill check, simplified (Tier 1)
- **Equipment:** assembled unit with the real tumbler, kettle, 90 °C water (thermometer ±1 °C), thermocouple
  taped to the sleeve inner surface at the tumbler contact, 20 N pull as in TC-M07, serial log, timer.
- **Procedure:** record zero; fill the tumbler with 90 °C water to 80 % of its volume; log the sleeve and tumbler
  outer-wall temperature every 5 min for 30 min; pull 20 N axially. Empty, let cool 30 min, record zero again.
- **Pass:** sleeve surface ≤ 50 °C throughout; no slip > 1 mm under 20 N; zero shift ≤ 1.0 g after cooling. If the
  tumbler wall exceeds 45 °C, record it: the tumbler is not vacuum-insulated and is outside the assumed use case.

### 2.11 TC-S02 — Slosh and tilt (Tier 1)
- **Equipment:** 300 mL water, phone slow-motion video or serial log at ≥ 10 Hz, shims for 1°, 2°, 3°, 4°
  (angle checked with a phone inclinometer, ±0.1° assumed).
- **Procedure:** (a) 10 simulated sips (pour out a weighed 20–100 g, shake 3 s, set down hard); compare the
  logged intake with the weighed amount; record the time from set-down to a valid reading and the decay of
  the raw load-cell signal (gives $\zeta$ for `mathematical_models.md` §2.4). (b) repeat 5 sips on each shim.
- **Pass (requirement R5):** every event error ≤ ±5.0 mL, level and at ≤ 3°; at 4° the reading is rejected.
  **Design target** (from the error budget, `mathematical_models.md` §5): ≤ ±2.0 mL level, ≤ ±1.5 mL extra at
  ≤ 3°. A result between target and ±5.0 mL passes but goes back into the error budget.

### 2.12 TC-K01 — No false events (Tier 1)
- **Equipment:** filled unit on a desk, timer.
- **Protocol (5 min):** tap the desk 20×; slide the unit 10 cm 5×; tilt it 10° and back 5×; carry it around
  the room and set it down without drinking 5×.
- **Pass:** 0 drink or refill events logged. Record how far the unit slides per tap and whether taps show in the
  raw signal (the foot element 5F is PLA or hard feet, not TPU).

### 2.13 TC-E01 — Noise immunity (Tier 1)
- **Equipment:** 250 g check mass, serial log of raw HX711 counts at 10 Hz, firmware test mode that
  advertises/transmits BLE continuously and cycles the LED ring between off and the 150 mA cap every 1 s.
- **Procedure:** 60 s quiet baseline (radio and ring off), then 60 s with radio and ring active.
- **Pass:** peak deviation ≤ ±1.0 g in the active phase; no brown-out or reset.

### 2.14 TC-P03 — Intake across charging (Tier 1 on USB-C; Qi runs Tier 2)
- **Equipment:** assembled unit with the VIN_DET divider fitted, tumbler with 400 g water, kitchen scale (±1 g) to
  weigh the removed water, USB-C charger ≥ 5 V 2 A, serial log (state, VIN_DET, events), stopwatch.
- **Procedure:** at rest, let the unit log a baseline. Plug in the charger (log must show CHARGING). Lift, pour
  out 50–150 g into a cup on the scale (simulated drink), set down. Unplug; wait for the cool-down to end (length
  from the TC-P01 zero-recovery time, O43). Also try a long press (tare) while charging. 5 runs on USB-C
  (Tier 2: 5 more on Qi).
- **Pass:** no event and no tare while VIN_DET is HIGH or during the cool-down; after cool-down one drink event
  per run, within ±5.0 mL of the scale value (R5); the baseline used is the pre-charge one (serial log).

### 2.15 TC-P04 — Battery runtime (Tier 1; 8-day target Tier 2)
- **Equipment:** fully charged TW102050, multimeter or USB power meter in series with the battery (+) lead
  (mean-current mode or 1 s logging), stopwatch.
- **Use profile (assumed, to be agreed with firmware):** 1 h with 8 drink cycles (lift, drink, set down), 2 short
  presses, one BLE connection of ≤ 5 min, the rest idle.
- **Procedure:** run the profile twice and record the mean battery current; record the idle current separately
  (rev Z: ring powered, all LEDs off; quiescent ≈12–24 mA *assumed*, `interfaces.md` §3). Optionally confirm by
  running the unit from full charge to the 3.4 V cut-off and noting the hours.
- **Pass (A + T):** runtime reported; Tier 1: mean current ≤ 41.7 mA, i.e. 1000 mAh / 41.7 mA ≥ 24 h.
  Tier 2 (ring switch fitted): ≤ 5.2 mA, i.e. ≥ 192 h ≈ 8 days.

### 2.16 TC-U02 — Daily goal and day reset (Tier 1)
- **Equipment:** bench electronics, phone with nRF Connect (GATT goal and time characteristics per
  `firmware/ble_protocol.md`), serial log.
- **Procedure:** (a) read the goal after a fresh flash; (b) write 1500 mL, reboot, read it back; (c) write the time
  with the time zone set so local midnight is 1 min away, log a drink before it; (d) reboot without a time write
  and check the 24 h fallback (firmware test build with a shortened period is acceptable; record it).
- **Pass:** (a) 2000 mL; (b) 1500 mL after reboot; (c) today's total = 0 within 5 s after local midnight, goal
  unchanged; (d) reset occurs at the fallback period after boot.
