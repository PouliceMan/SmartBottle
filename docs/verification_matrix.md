# Verification Matrix

**Owner:** systems-expert · **Updated:** 2026-11-03 · Requirements R1–R20 are defined in
`docs/system_specification.md` §2. Thresholds are for CAD **v4.3E concept E** (v4.2 lower half +
rigid cup + swappable sleeve; v4.2 collet is the fallback) with **all printed parts in PLA** (user decision
2026-10-26). The DeviceMart parts arrived 2026-10-26; first v4.3E print 2026-10-28. No test case has a recorded result yet.

## 1. Summary

| Case | Title | Requirement | Pass criterion | Stage | Status |
|---|---|---|---|---|---|
| TC-I01 | Design inspection | R1, R3, R10 | checklist §2.1 all "yes" | 4 | Pending |
| TC-M01 | Cradle floats freely | R9 | lateral 2.5 N push changes a 100 g check reading by ≤ 1.0 g | 4 | Pending |
| TC-M05 | Overload and drop | R7 | zero shift ≤ 1.0 g after 20 N push and 3 × 0.5 m drops | 5 | Pending |
| TC-M06 | Lift-off (bayonet) stop | R8 | key gap 0.4 ± 0.1 mm; zero shift ≤ 1.0 g after 20 lifts by the tumbler | 4 | Pending |
| TC-M07 | Tumbler grip range | R2 | Ø70, Ø72, Ø74 mm test cylinders held, no slip under 20 N axial pull, no PLA finger cracks | 4 | Pending |
| TC-M08 | Hot-fill grip check | R20 | finger surface ≤ 50 °C over 60 min with 90 °C water; no slip under 20 N; zero shift ≤ 1.0 g after cooling | 4 / 5 | Pending |
| TC-S01 | Static linearity | R4 | ≤ ±3.0 mL, 0–500 mL, 3 cycles | 2 / 5 | Pending |
| TC-S02 | Slosh and tilt | R5 | every event error ≤ ±5.0 mL (R5); design target ≤ ±2.0 mL level, ≤ ±1.5 mL extra at ≤ 3°; > 3° rejected | 5 | Pending |
| TC-K01 | No false events | R6 | 0 false events in the disturbance protocol | 5 | Pending |
| TC-E01 | Noise immunity | R12 | ≤ ±1.0 g peak during BLE TX and LED-ring updates, no resets | 2 / 5 | Pending |
| TC-P01 | Charging temperature | R11, R20 | LiPo surface ≤ 42 °C over a full 500 mA charge, USB-C and Qi; PLA surfaces within 3 mm of heat sources ≤ 50 °C (closed base, Qi) | 2 / 5 | Pending |
| TC-P02 | Charge current | R14 | CC-phase current 450–550 mA | 2 | Pending |
| TC-U01 | Button and idle state | R15, R16 | 20/20 short presses show progress, 0 tares; 10/10 long presses tare; tare kept over 10 sleep/wake cycles | 2 / 5 | Pending |
| TC-P03 | Intake across charging | R17 | 0 events while charging; drink taken on the charger logged within ±5.0 mL after the 120 s cool-down, 5/5 runs, USB-C and Qi | 2 / 5 | Pending |
| TC-P04 | Battery runtime | R18 | mean battery current ≤ 5.2 mA over the use profile (≈8 days from 1000 mAh) | 2 / 5 | Pending |
| TC-U02 | Daily goal and day reset | R19 | default 2000 mL; BLE-written goal kept after reboot; total resets at local midnight (synced) and 24 h after boot (unsynced) | 2 / 5 | Pending |

## 2. Procedures

### 2.1 TC-I01 — Design inspection
- **Equipment:** assembled unit, caliper, CAD v4 assembly.
- **Checklist:** (a) water touches only the COTS tumbler; (b) OD ≤ 86 mm and height per spec;
  (c) no buzzer or other audible device fitted; (d) no wire crosses from the static base to the cradle.
- **Pass:** all four "yes".

### 2.2 TC-M01 — Cradle floats freely (skirt gap ≈1.0 mm in v4)
- **Equipment:** 100 g check mass, force gauge (±0.1 N), serial log of the calibrated reading.
- **Procedure:** seat an empty tumbler, tare, place the 100 g mass. Push the tumbler rim sideways with 2.5 N
  at 0°, 90°, 180°, 270°; record the reading during the push and after release.
- **Pass:** every reading within ±1.0 g of 100 g during the push, and within ±0.5 g after release
  (a binding skirt or key would carry load and shift the reading). A feeler gauge is not used: the skirt hides the gap.

### 2.3 TC-M05 — Overload stop (0.35 mm) and drop
- **Equipment:** 2.04 kg mass or force gauge (20 N), wooden platen, 250 g check mass.
- **Procedure:** record zero and the 250 g reading. Press 20 N on the tumbler rim for 30 s (the stop must
  take the load). Drop the assembled unit with 250 mL water 3 × from 0.5 m, flat on the base. Repeat readings.
- **Pass:** no visible damage; zero shift ≤ 1.0 g; 250 g reading within ±1.0 g of the start value.
- **PLA note (2026-10-26):** PLA is more brittle than the ASA once planned for the cradle; inspect the collet
  fingers, bayonet keys and screw bosses for cracks or whitening after each drop.

### 2.4 TC-M06 — Lift-off stop (0.4 mm gap)
- **Equipment:** feeler gauges 0.30 / 0.40 / 0.50 mm, 500 mL water in the tumbler, serial log.
- **Procedure:** (a) before closing the base, with the cradle on the load cell and no tumbler, check the
  up-gap between each bayonet key and its keyway leg: 0.30 mm must enter, 0.50 mm must not.
  (b) Record the zero offset; lift the full unit 20 × by the tumbler only (the keys must carry the base); set it
  down each time and log the rest reading.
- **Pass:** gap 0.4 ± 0.1 mm at both keys; final zero shift ≤ 1.0 g; no visible gap change at the keys after
  the 20 lifts. CAD v4.2 has 0.400 mm in the assembly; retune after the load-cell deflection test (O8).

### 2.5 TC-M07 — Grip range
- **Equipment:** printed or turned test cylinders Ø70.0, Ø72.0, Ø74.0 mm (±0.1 mm), force gauge.
- **Procedure:** clamp each cylinder with the collar, tightened **snug only** (PLA condition from
  `mechanical/custom_parts_dfm.md` §PLA fallback); pull up 20 N axially. Also try the real tumbler (OD measured at
  25–29 mm above its base, O30).
- **Pass:** no slip > 1 mm; collar not bottomed out at Ø70; no crack or stress-whitening at the PLA finger roots
  after 5 clamp cycles at Ø70.
- **v4.3E note (2026-11-03):** for concept E, run the same 20 N pull on the real tumbler in the sleeve sized from the
  gauge rings (O41: pull-out ≥ 20 N, insertion force acceptable, twist-lock holds); the collar and finger-root
  criteria apply only to the v4.2 fallback.
- **PLA note (2026-10-26, v4.2 fallback):** the v4.2 range ≈Ø70.3–73.6 assumed a TPU grip ring and floor tray; without TPU
  squeeze or friction the holding force relies on finger preload alone, and the Ø70 end gives ≈52 MPa finger-root
  stress vs ≈30–40 MPa PLA interlayer strength (*assumed*). Run on the PLA replacement parts (pending mechanical
  proposal). The result feeds O36 (narrow R2 or change the ring).

### 2.5a TC-M08 — Hot-fill grip check (R20)
- **Equipment:** assembled unit with the real tumbler, kettle, 90 °C water (thermometer ±1 °C), thermocouple
  taped to a collet finger at the tumbler contact, force gauge (20 N), serial log, timer.
- **Procedure:** record zero; fill the tumbler with 90 °C water to 80 % of its volume; log the finger and tumbler
  outer-wall temperature every 5 min for 60 min; then pull 20 N axially on the tumbler. Empty, let cool to room
  temperature for 30 min and record zero again.
- **Pass:** finger surface ≤ 50 °C throughout; no slip > 1 mm under 20 N; zero shift ≤ 1.0 g after cooling; no
  visible finger deformation. If the tumbler wall exceeds 45 °C, record it: the tumbler is not vacuum-insulated
  and is outside the assumed use case.

### 2.6 TC-S01 — Static linearity
- **Equipment:** kitchen or lab scale (±0.1 g) to weigh water, 20 ± 2 °C water, serial log.
- **Procedure:** tare with the empty tumbler; add water in 100 g steps to 500 g and remove it again; 3 cycles.
- **Pass:** |reported − reference| ≤ 3.0 mL at every step.

### 2.7 TC-S02 — Slosh and tilt
- **Equipment:** 300 mL water, phone slow-motion video or serial log at ≥ 10 Hz, shims for 1°, 2°, 3°, 4°
  (angle checked with a phone inclinometer, ±0.1° assumed).
- **Procedure:** (a) 10 simulated sips (pour out a weighed 20–100 g, shake 3 s, set down hard); compare the
  logged intake with the weighed amount; record the time from set-down to a valid reading and the decay of
  the raw load-cell signal (gives $\zeta$ for `mathematical_models.md` §2.4). (b) repeat 5 sips on each shim.
- **Pass (requirement R5):** every event error ≤ ±5.0 mL, level and at ≤ 3°; at 4° the reading is rejected.
  **Design target** (from the error budget, `mathematical_models.md` §5): ≤ ±2.0 mL level, ≤ ±1.5 mL extra at
  ≤ 3°. A result between target and ±5.0 mL passes but goes back into the error budget.

### 2.8 TC-K01 — No false events
- **Equipment:** filled unit on a desk, timer.
- **Protocol (5 min):** tap the desk 20×; slide the unit 10 cm 5×; tilt it 10° and back 5×; carry it around
  the room and set it down without drinking 5×.
- **Pass:** 0 drink or refill events logged.
- **PLA note (2026-10-26):** the foot ring 5F was TPU (desk grip, some damping); with the PLA replacement
  (pending) record how far the unit slides per tap and whether taps show in the raw signal.

### 2.9 TC-E01 — Noise immunity
- **Equipment:** 250 g check mass, serial log of raw HX711 counts at 10 Hz, firmware test mode that
  advertises/transmits BLE continuously and cycles the LED ring between off and the 150 mA cap every 1 s.
- **Procedure:** 60 s quiet baseline (radio and ring off), then 60 s with radio and ring active.
- **Pass:** peak deviation ≤ ±1.0 g in the active phase; no brown-out or reset.

### 2.10 TC-P01 — Charging temperature at 500 mA
- **Equipment:** TP4056 with R_PROG = 2.4 kΩ (500 mA), USB-C 5 V supply, the 5 V 1 A Qi TX from the ordered set,
  thermocouples (IR is unreliable on glossy PLA) on the LiPo surface, the TP4056 IC, in the Part 5 cavity and on
  the PLA surfaces closest to the Qi RX PCB/coil, the TP4056 and D1/D2, timer.
- **Procedure:** discharge the TW102050 (1000 mAh) to 3.4 V; charge until the TP4056 shows "full"; log
  temperatures every 5 min. Run once on the bench (open air, USB-C) and once in the closed base on the Qi pad.
- **Pass:** LiPo surface ≤ 42 °C throughout both runs (R11). In the closed-base Qi run, every logged PLA surface
  ≤ 50 °C (R20; margin ≥ 5 K to the PLA glass transition ≈55–60 °C, *assumed* generic). After the run, check the
  Part 5 pockets for softening or warping. Also log the TP4056 IC temperature and the zero offset 120 s after
  charging stops (inputs to `mathematical_models.md` §4 and to the thermal open issue O18).
- **Safety:** never connect SuperMini USB and the battery at the same time until bench step B0.6 is done (O14).

### 2.11 TC-P02 — Charge current
- **Equipment:** multimeter on the 10 A / mA range in series with the battery (+) lead, USB-C 5 V supply,
  battery at 3.5–3.9 V (constant-current phase).
- **Procedure:** measure R_PROG out of circuit (expect 2.4 kΩ); start the charge; read the current after 60 s and
  after 10 min. Repeat with Qi input.
- **Pass:** 450–550 mA on both inputs. Below 450 mA on Qi means the RX cannot supply the input power; record it.

### 2.12 TC-U01 — Button and idle state
- **Equipment:** assembled electronics (bench is enough), serial log of button events and weight, stopwatch.
- **Procedure:** (a) 20 short presses (≈0.3 s) at random intervals; (b) 10 long presses (≈2 s) with a 100 g mass
  on and off; (c) 5 fast double taps; (d) tare, wait for idle (light sleep) and wake by motion, 10 cycles.
- **Pass:** (a) ring shows today's progress for 3 ± 0.5 s every time and no tare is logged; (b) 10/10 tares,
  each confirmed by the white flash; (c) no long-press action and no more than 2 short-press events per double
  tap (debounce works); (d) zero reading within ±1.0 g and today's total unchanged after every wake.

### 2.13 TC-P03 — Intake across charging
- **Equipment:** assembled unit with the VIN_DET divider fitted, tumbler with 400 g water, kitchen scale (±1 g) to
  weigh the removed water, USB-C supply and the Qi TX, serial log (state, VIN_DET, events), stopwatch.
- **Procedure:** at rest, let the unit log a baseline. Plug in the charger (log must show CHARGING). Lift, pour
  out 50–150 g into a cup on the scale (simulated drink), set down. Unplug; wait for the 120 s cool-down to end.
  Also try a long press (tare) while charging. 5 runs on USB-C, 5 on Qi.
- **Pass:** no event and no tare while VIN_DET is HIGH or during the cool-down; after cool-down one drink event
  per run, within ±5.0 mL of the scale value (R5); the baseline used is the pre-charge one (serial log).

### 2.14 TC-P04 — Battery runtime
- **Equipment:** fully charged TW102050, multimeter or USB power meter in series with the battery (+) lead
  (mean-current mode or 1 s logging), stopwatch.
- **Use profile (assumed, to be agreed with firmware):** 1 h with 8 drink cycles (lift, drink, set down), 2 short
  presses, one BLE connection of ≤ 5 min, the rest idle in light sleep.
- **Procedure:** run the profile twice and record the mean battery current; record the idle (light-sleep) current
  separately with RING_EN LOW.
- **Pass (A + T):** mean current ≤ 5.2 mA, i.e. 1000 mAh / 5.2 mA ≥ 192 h ≈ 8 days. Report the runtime estimate.

### 2.15 TC-U02 — Daily goal and day reset
- **Equipment:** bench electronics, phone with nRF Connect (GATT goal and time characteristics per
  `firmware/ble_protocol.md`), serial log.
- **Procedure:** (a) read the goal after a fresh flash; (b) write 1500 mL, reboot, read it back; (c) write the time
  with the time zone set so local midnight is 1 min away, log a drink before it; (d) reboot without a time write
  and check the 24 h fallback (firmware test build with a shortened period is acceptable; record it).
- **Pass:** (a) 2000 mL; (b) 1500 mL after reboot; (c) today's total = 0 within 5 s after local midnight, goal
  unchanged; (d) reset occurs at the fallback period after boot.
