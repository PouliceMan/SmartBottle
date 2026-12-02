# Stage 2 — Bench Wiring & Test Plan

**Owner:** electronics-expert · **Updated:** 2026-11-03 (Tier 0 rev Z, stock 1 A, no scope) · Pin map: `schematics.md` §1.
Rule: **one subsystem at a time**, each step passes before the next is wired. Record every result in the
"Result" column and copy confirmed numbers into `components_datasheets.md` as `measured`.

**Tier 0 (by 2026-12-01)** uses only parts in hand (rev Z, `schematics.md` §3.1.0). Steps marked **[Tier 2]** need FETs,
diodes or Qi charging and are run only if time allows.

**Instruments (assumed available):** multimeter (V, mA, **10 A jack**, Ω, diode mode), calipers, kitchen scale (≥ 1 g),
reference masses (water in a tared cup: 1 mL ≈ 1 g), IR thermometer, laptop, soldering iron (through-hole level).
**Not assumed:** oscilloscope, bench supply, hot-air station, SMD rework. A USB power meter helps if one is available.

**Practical gotchas (1 A charging):**
- **Current above ≈ 200 mA: use the multimeter's 10 A jack.** The mA jack fuse is often 200–400 mA and blows at 1 A
  (`assumed`, read your meter). Use short, thick leads; the meter's burden voltage lowers the current slightly.
- **USB-C source: a wall charger rated ≥ 2 A at 5 V.** A laptop port (0.5–0.9 A) sags or trips. If a C-to-C cable gives
  no 5 V on the module, use an A-to-C cable (the module may lack CC resistors).
- **IR thermometer:** glossy pouch foil and IC packages read low (low emissivity). Stick a small **masking/Kapton tape
  patch** on each spot (cell centre, TP4056 IC, nearest PLA) and aim at the tape.
- **No oscilloscope:** supply-dip tests use a **brownout count**. The firmware prints `esp_reset_reason()` at boot; run
  20 trials; pass = 0 × `ESP_RST_BROWNOUT` and 0 unexpected resets.

**Safety:** LiPo never shorted; check battery polarity before every connection; charge only while supervised on a
non-flammable surface. **Flash the SuperMini only with the battery switch OFF (or the cell unplugged); charge only with it ON** (rev Z wires SYS to the cell; O14, B0.6).

**Temperature limits (decision 2026-11-03):** LiPo surface **≥ 42 °C = stop the charge** (unplug USB-C; R11 / TC-P01).
**PLA ≤ 50 °C = pass** (R20; aim ≤ 45 °C; PLA Tg ≈ 55–60 °C `assumed`, generic). On a stop, let it cool and apply B8.4.

---

## Tier 0 order (rev Z, all parts in hand)

| Order | Step | What | Notes |
|---|---|---|---|
| 1 | B0 | Incoming inspection + envelopes | B0.4 and B0.6 before anything touches the battery |
| 2 | B1 | SuperMini on laptop USB | Battery not connected |
| 3 | B4 | HX711 + load cell on USB | M4/M5 in hand |
| 4 | B5 | MPU-6050 | Optional in Tier 0 (IMU optional) |
| 5 | B7 | Tare button, kit 12 × 12 | Also the product switch |
| 6 | B2 | Charge test at stock 1 A, nothing on OUT | First charge supervised, temperature log |
| 7 | B2Z | Rev Z termination with load | Replaces B2b |
| 8 | B3 | MCU on battery via OUT+ | Current = runtime |
| 9 | B6.1–3 | Ring on SYS (= OUT+), capped | No ring switch |
| 10 | B8.1 + B8.3Z | Charge in the closed PLA base, USB-C | TC-P01 (USB), R20 |
| 11 | B9 | Integration and drift | The key test |
| [Tier 2] | B2b, B6.4, B8.2–3 Qi | Power path, ring switch, Qi charging | Needs O38 parts |

**Dividers on the bench:** SYS sense divider 2 × 10 kΩ (≈ 190 µA at 3.8 V; same as the product Tier 0 divider since 2026-11-30). Disconnect or
subtract it before any sleep-current measurement.

---

## B0 — Incoming inspection & envelopes (before any wiring)

| # | Item | Measure / check | Result |
|---|---|---|---|
| B0.1 | Qi RX | Coil OD + thickness, RX PCB L × W × H (incl. tallest part), cable length coil→PCB, output pads | |
| B0.2 | Qi TX | Board size, input connector/voltage marking | |
| B0.3 | HX711 module | L × W, header height, pin order (E+ E− A− A+ B− B+ / GND DT SCK VCC), RATE pin state | |
| B0.4 | TP4056 "4056 V107" | L × W × H, USB-C position, pads B+ B− OUT+ OUT−; continuity IN− ↔ OUT− (expect 0 Ω) and B− ↔ OUT− (expect not shorted); **find a solderable IN+/VBUS point for VIN_DET**; R_PROG marking "122"? Does a C-to-C cable give 5 V? Photo of both sides | |
| B0.5 | Battery | L × W × T, lead length, connector type, **polarity**. Label read 2026-11-03: 3.7 V 1000 mAh 3.7 Wh, KC; rest 3.93 V | |
| B0.6 | SuperMini | Height with headers; LDO marking; **diode-mode test USB VBUS ↔ 5V pin** (is there a diode? decides O14) | |
| B0.7 | GY-521 | L × W, hole positions, pull-up resistor values | |
| B0.8 | WS2812B ring | OD / ID / thickness, pad positions (VDD, GND, DIN, DOUT) and angle | |
| B0.9 | Load cell | Bridge resistances E+–E−, A+–A− (≈ 1 kΩ?), wire colours, load direction arrow | |
| B0.10 | Kit | Confirm in hand: 220 Ω, 330 Ω, 1 kΩ, 10 kΩ (≥ 10 pcs), 220 µF (≥ 6.3 V), 10 µF, 100 nF. Tier 0 needs nothing else | |

→ Send B0.1, B0.3, B0.4, B0.6, B0.7, B0.8 dimensions to mechanical (via orchestrator → `interfaces.md` §1).

## B1 — MCU alone (USB power)
1. SuperMini on breadboard, USB to laptop, **battery not connected**. Flash blink on GPIO8 (onboard LED) + serial print.
2. Confirm board package / upload settings (USB-CDC on boot). Print `esp_reset_reason()` at boot (used by B3/B6/B9).
   **Pass:** blink + serial output + reset reason printed.

## B2 — Charge test at the stock 1 A (no MCU, nothing on OUT)
**No R_PROG swap** (decision 2026-11-03).
1. **Identify R_PROG (record only):** the SMD resistor from TP4056 pin 2 (PROG) to GND, often silkscreen R3, marking
   "122" (1.2 kΩ). Unpowered, Ω between pin 2 and pin 3: ≈ 1.2 kΩ (in-circuit, may read slightly low).
2. Battery → B+/B− (**check polarity**). Multimeter on the **10 A jack** in series with B+. Tape patches on the cell
   centre and on the TP4056 IC. USB-C from a **≥ 2 A wall charger**. Open air, nothing on OUT+/OUT−.
3. Log every 10 min to termination: charge current, VBAT (meter across B+/B−, briefly), cell and IC temperature.
4. **Pass:** CC current 0.9–1.1 A (±10 % of 1200 V / 1.2 kΩ; if lower while the IC is very hot, record it as thermal
   throttling); termination at 4.2 V ± 1 % with the current falling to ≈ 100 mA (STDBY LED); **cell < 42 °C throughout**
   (R11). Stop at ≥ 42 °C. Record the total charge time (expect ≈ 1 h from 3.93 V, `assumed`).
5. Fallback if a limit fails: limit the input to 0.5 A (current-limited bench supply, if one can be borrowed), or an
   R_PROG swap by a skilled helper. **Practise any swap on the spare TP4056 module first.**

## B2Z — Rev Z termination with load (Tier 0; replaces B2b)
Rev Z (`schematics.md` §3.1.0) puts the system on OUT+. Check that the charger still terminates with a load ≤ 50 mA.
1. Dummy load on OUT+/OUT−: **2 × 220 Ω in parallel = 110 Ω** → ≈ 38 mA at 4.2 V (≈ 80 mW per 1/4 W resistor).
2. Start from a partly discharged cell (≤ 4.0 V). USB-C in. Meter (10 A jack) in the **battery lead**.
3. **Pass:** the STDBY LED comes on and the cell current falls to ≈ 60 mA or less (100 mA total minus 38 mA load). Log
   VBAT for 30 min after termination: it may fall to ≈ 4.05 V and restart charging (micro-cycling, accepted).
4. VIN_DET divider on the TP4056 IN+ point: node 2.85–3.30 V with USB-C (k = 0.600), ≈ 0 V without.

## B2b — [Tier 2] Power path (O13)
Build `schematics.md` §3.1.1 on perfboard: Q1, D2, R_PD 1 kΩ, VIN_DET divider. Dummy load 4 × 220 Ω parallel (≈ 70 mA).
1. On battery, no VIN: SYS vs BAT drop (≤ 10 mV). 2. USB-C in: SYS ≈ 4.4–4.7 V; the battery lead shows only charge current.
3. Termination with load: the STDBY LED comes on. 4. Unplug under load with the MCU (B3), cell ≈ 3.5 V: (a) pull USB-C,
(b) slide off the Qi pad slowly. **Pass (no scope):** 20 trials each, 0 brownout resets. If (b) fails, fit D3 (rev D).
5. Q1/D2 temperature after 30 min ≈ ambient. **Note:** Qi at 1 A overloads D1 and the RX (`schematics.md` §2.5).

## B3 — Battery-powered MCU (rev Z)
1. Flash first, then **unplug USB from the SuperMini**. TP4056 OUT+ → SuperMini 5V, OUT− → GND. Meter in series in OUT+.
2. Measure the 3V3 rail and the current in the Tier 0 MVF build (MCU awake, BLE off): idle loop, HX711 sampling, IMU on/off,
   80 vs 160 MHz. **Pass:** 3V3 = 3.25–3.35 V. Current × 850 mAh gives runtime (target ≥ 1 day: needs ≤ 35 mA total incl.
   the ring floor; `schematics.md` §2.6 warns 43–62 mA is likely).
3. [Tier 1] BLE advertising + connected at VBAT 3.4–3.6 V: brownout count over 20 radio bursts/connects. If any
   brownout occurs, raise the SYS cutoff to 3.5 V.
4. VIN_DET on GPIO20: HIGH with USB-C on the TP4056, LOW without (battery still connected, SuperMini USB unplugged).
5. SYS divider on GPIO1; calibrate the ADC reading vs the multimeter at 3 VBAT points (USB-C unplugged).

## B4 — HX711 + load cell (USB power OK, battery disconnected)
1. HX711 VCC → 3V3, GND → GND, DT → GPIO7, SCK → **GPIO10**. 10 µF + 100 nF at HX711 VCC.
   Measure noise first **without**, then **with** the 100 nF across A+/A− (schematics §3.7); keep it if noise is not worse.
2. Load cell clamped by its fixed end (M5) to a rigid block; load on the live end in the arrow direction. Leads twisted in
   pairs, cable clamped ≤ 10 mm from the exit, nothing touching the live end.
3. Raw-count noise (std. dev. of 100 samples, 10 Hz) with no load → grams after calibration.
4. Calibrate with 0 / 100 / 250 / 500 / 750 g; check linearity (max deviation from fit).
5. Zero drift: no load, 30 min log. **Pass target:** noise ≤ 1 g rms, linearity ≤ 2 g (assumed targets — confirm with systems).

## B5 — MPU-6050 (optional in Tier 0)
1. VCC → 3V3, SDA → GPIO4, SCL → GPIO5, INT → GPIO0. I²C scan → 0x68.
2. Log accel at rest (noise) and during tap / lift; verify INT fires on motion. Note the axis orientation for CAD Part 4.

## B6 — WS2812B ring on SYS (rev Z: SYS = TP4056 OUT+)
1. Ring VDD → OUT+, GND → star point (OUT−), DIN → 330 Ω → GPIO6. 220 µF + 100 nF at the ring feed. USB-C unplugged
   for steps 1–3; SuperMini on battery (B3) or on laptop USB with **nothing on its 5V pin** and OUT− ↔ SuperMini GND.
2. Light one pixel, then the full ring at the brightness cap. Meter in the VDD line: **all-off quiescent** and capped current.
3. Data at VBAT = 4.2 V (worst case for V_IH) and at 3.6 V. **Pass:** no flicker/wrong colours; capped current ≤ 150 mA;
   ring switch-on of a capped animation gives 0 brownout resets in 20 trials. Record the all-off current: it sets the
   Tier 0 runtime (`schematics.md` §2.6).
4. With USB-C plugged in: the firmware turns the ring off while VIN_DET is HIGH (needed for rev Z termination, B2Z).
5. **[Tier 2] Ring switch** (Q2/Q3, `schematics.md` §3.6): RING_EN on/off, ring-off current ≤ 10 µA, RING_EN off at reset,
   **pass (no scope):** 0 brownout resets in 20 RING_EN switch-ons at the cap; if any, fit the rev D soft start.

## B7 — Tare button
Kit 12 × 12 switch (also the product switch, 2026-11-03), GPIO3 → GND. Verify debounce (no double events over 50 presses)
and short/long press discrimination.

## B8 — Charging in the base
1. Qi RX open-circuit voltage at 0 mm gap (information only; TX powered per its marking).
2. **[Tier 2] Qi charging.** At the stock 1 A the RX would carry ≈ 1.04–1.12 A, above its 1 A rating, and D1 above its own
   1 A rating. Run only after an input limit of ≤ 0.5 A exists (R_PROG swap) or the RX holds ≥ 4.5 V at 1.1 A (meter at the
   RX output, 10 A jack, 5 min, supervised). Then PLA plates 1/2/3 mm between the coils, offsets 0/5/10 mm.
3. **Z: USB-C full charge in the closed printed base** (TC-P01 USB, R20). Rev Z system awake with the ring off. Tape patches;
   readings every 10 min of the TP4056 IC, cell surface, load-cell body and nearest PLA (through the vent or the USB-C window,
   or with the lid off for 10 s). **Pass:** cell < 42 °C (stop at ≥ 42 °C); PLA ≤ 50 °C (R20); load cell ≤ 3 K above ambient.
4. **If a limit fails:** apply in order and re-test after each:
   a. **Vents** in Part 5 at the TP4056 (outer wall, by the USB-C window); mechanical proposes 1.5 mm stand-offs + a vent (O43).
   b. **Larger air gap:** TP4056 ≥ 3 mm → ≥ 5 mm from PLA, the cell and the load cell/HX711.
   c. **Stand-offs:** TP4056 on point contacts so the hot IC side faces air.
   d. **Lower the current:** 0.5 A current-limited bench supply on the input (if available), or an R_PROG swap by a skilled
      helper (practise on the spare module). Charge time rises from ≈ 1.3 h to ≈ 2.5 h (`assumed`).
   e. Last resort: charge with the TP4056 lid/side open (prototype only).
   Report a–c to mechanical (CAD changes) and to systems if the charge time changes.

## B9 — Integration & interference (the key test)
All subsystems on, battery-powered (rev Z). Log HX711 noise/offset with: ring off/on (capped), USB-C charging off/on
(incl. zero drift during and up to 30 min after a 1 A charge, to size the COOLDOWN: weight-stable exit, max 20 min
`assumed`). [Tier 1/2] BLE idle/connected, Qi charging. Any condition that moves the zero by > 1 g or raises noise → fix
grounding/layout (or add a foil shield on the cell leads) before CAD freeze. Count brownout resets over the whole run (pass: 0).
