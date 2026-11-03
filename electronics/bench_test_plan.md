# Stage 2 — Bench Wiring & Test Plan

**Owner:** electronics-expert · **Updated:** 2026-10-26 · Pin map: `schematics.md` §1 (rev C).
Rule: **one subsystem at a time**, each step passes before the next is wired. Record every result in the
"Result" column and copy confirmed numbers into `components_datasheets.md` as `measured`.

**Instruments:** multimeter (V, mA, µA, Ω, diode mode), calipers, kitchen scale (≥ 1 g resolution),
reference masses (water in a tared cup: 1 mL ≈ 1 g at room temperature), USB power meter if available, phone thermometer/IR thermometer if available.

**Safety:** LiPo never shorted; check battery polarity before every connection; charge only while supervised on a
non-flammable surface; never connect SuperMini USB and SYS/VBAT at the same time until B0.6 has cleared it.

**Temperature limits (C10 resolved):** LiPo surface **≤ 42 °C = pass** (requirement R11 / TC-P01). **≥ 45 °C = abort
immediately**: unplug the charger, let the cell cool, do not continue that configuration. 42–45 °C = fail, stop the run and
apply the mitigations listed in B8. All printed parts are **PLA** (user decision 2026-10-26, no ASA); PLA glass transition
≈ 55–60 °C (`assumed`, generic value, no filament datasheet) → PLA contact surfaces ≤ 45 °C (≥ 10 K margin; Part 5 carries
the load-cell fixed end, so creep matters before Tg is reached).

---

## Day 1 without power-path parts (2026-10-26)
Arrived: the DeviceMart order. **Missing (O38):** P-FETs, 2N7002, 1N5819, SOT-23 adapters, 2.4 kΩ SMD, **100 kΩ (none in the
lab kit)**, M4/M5 screws. Nothing printed yet.

| Step | Today? | How / limitation |
|---|---|---|
| B0 | **Yes, first** | Full inspection; B0.6 (VBUS ↔ 5V diode) before anything touches the battery |
| B1 | **Yes** | SuperMini on laptop USB |
| B2 | **Yes, with kit R_PROG** | Swap R_PROG to the kit fallback 1 k + 1 k + 330 Ω (2.33 kΩ, ≈ 515 mA). Do not charge on the stock 1.2 kΩ (1 A = 1C). B2.4 with nothing on OUT+/OUT− |
| B2b | **Blocked** | Needs Q1 (P-FET) + D2 (1N5819) |
| B3 | **Blocked** | Needs the B2b power path (SYS rail) |
| B4 | **Yes** | MCU on USB, HX711 on 3V3. No M5 screw: clamp the fixed end in a vise / to a block with any lab M5 or a C-clamp; record the clamping method |
| B5 | **Yes** | MCU on USB |
| B6 steps 1–3 | **Yes, modified** | Ring VDD ← **TP4056 OUT+** (cell via the protection FETs), ring GND ← TP4056 OUT− tied to SuperMini GND. **Nothing on the SuperMini 5V pin**; SuperMini on laptop USB; **TP4056 USB-C unplugged** during B6 (no charger on a loaded OUT without the power path). Power the ring before driving DIN |
| B6 step 4 | **Blocked** | Ring switch needs Q2/Q3 (P-FET + 2N7002) |
| B7 | **Yes** | Use the 12 × 12 kit switch (breadboard only, C12) |
| B8 step 1 | **Yes** | Qi RX open-circuit voltage only |
| B8 steps 2–3 | **Blocked** | Need PLA plates / printed Part 5 and the integrated system |
| B9 | **Blocked** | Needs B2b + B3 + prints |

**Dividers on the bench:** the SYS sense divider is **2 × 10 kΩ** (not the final 2 × 100 kΩ, none in the kit). It draws
≈ 190 µA at 3.8 V instead of 19 µA: fine for calibration, but **disconnect it before any sleep-current measurement**, or
subtract it. ADC source impedance 5 kΩ instead of 50 kΩ only helps accuracy.

---

## B0 — Incoming inspection & envelopes (day of delivery, before any wiring)

| # | Item | Measure / check | Result |
|---|---|---|---|
| B0.1 | Qi RX | Coil OD + thickness, RX PCB L × W × H (incl. tallest part), cable length coil→PCB, output pads | |
| B0.2 | Qi TX | Board size, input connector/voltage marking | |
| B0.3 | HX711 module | L × W, header height, pin order (E+ E− A− A+ B− B+ / GND DT SCK VCC), RATE pin state | |
| B0.4 | TP4056 | L × W × H, USB-C position, pads present (B+ B− OUT+ OUT− = protected variant?), continuity IN− ↔ OUT− (expect 0 Ω) and B− ↔ OUT− (expect not shorted), photo of both sides | |
| B0.5 | Battery | L × W × T, lead length, connector type, **polarity** | |
| B0.6 | SuperMini | Height with headers; LDO marking; **diode-mode test USB VBUS ↔ 5V pin** (is there a diode?) | |
| B0.7 | GY-521 | L × W, hole positions, pull-up resistor values | |
| B0.8 | WS2812B ring | OD / ID / thickness, pad positions (VDD, GND, DIN, DOUT) and angle | |
| B0.9 | Load cell | Bridge resistances E+–E−, A+–A− (≈ 1 kΩ?), wire colours, load direction arrow | |
| B0.10 | Lab bins | Confirm lab-bin parts (`components_datasheets.md` §8): 1N5819 × 2, P-FET (AO3401A-class), 2N7002, 470 µF, 100 nF, 10 µF, 2.4 kΩ SMD. Known 2026-10-26: no 100 kΩ in the kit (bench divider 2 × 10 kΩ); FETs, 1N5819, 2.4 kΩ missing (O38) → order | |

→ Send B0.1, B0.3, B0.4, B0.6, B0.7, B0.8 dimensions to mechanical (via orchestrator → `interfaces.md` §1).

## B1 — MCU alone (USB power)
1. SuperMini on breadboard, USB to laptop. Flash blink on GPIO8 (onboard LED) + serial print.
2. Confirm board package / upload settings (USB-CDC on boot). **Pass:** blink + serial output.

## B2 — R_PROG swap + battery + TP4056 (no MCU)
**B2.1 Identify R_PROG (photo-ID hint).** Photograph the module top side under good light and zoom in. Find the
TP4056 (SOP-8, marked "TP4056" or "4056"); pin 1 is at the dot/notch, pin 2 is the next pin on the same side.
R_PROG is the small SMD resistor whose one pad traces to **pin 2 (PROG)** and the other to GND (pin 3 / the GND pour),
usually right beside the IC, often silkscreen **R3**, marking **"122"** (= 12 × 10² Ω = 1.2 kΩ). Do not confuse it
with the two LED resistors (often "102" = 1 kΩ) that trace to pins 6/7 and the LEDs.
**B2.2 Confirm.** Unpowered, multimeter Ω between pin 2 and pin 3: expect ≈ 1.2 kΩ (in-circuit, may read slightly low).
**B2.3 Swap.** Remove it (two irons, or hot air, or solder-blob both ends and slide off). Fit **2.4 kΩ SMD ("242")**.
Kit fallback: 1 kΩ + 1 kΩ + 330 Ω in series (2.33 kΩ → 515 mA), leads ≤ 15 mm, heat-shrunk, soldered pin-2 pad → GND pad.
Re-measure: 2.3–2.45 kΩ. Swap both modules.
**B2.4 Charge test.** Battery → B+/B− (**check polarity**). Ammeter in series with B+. USB-C into TP4056.
Measure charge current at VBAT ≈ 3.7 V. Module + cell temperature at 10 and 30 min, then every 30 min to termination
(IR thermometer; TC-P01 needs the **full** charge). Open air, nothing on OUT+/OUT−.
**Pass:** 450–550 mA (±10 % of 1200 V/R_PROG); termination at 4.2 V ± 1 % with current falling to ≈ 50 mA;
**cell ≤ 42 °C** (R11). Cell ≥ 45 °C → abort immediately (unplug). Open-air values are the best case; the closed base is B8.

## B2b — Power path (O13), before the MCU is connected to the battery
Build §3.1 of `schematics.md` on perfboard: Q1, D2, R_PD 1 kΩ, VIN_DET divider. Dummy load on SYS: 4 × 220 Ω (kit) in
parallel = 55 Ω → ≈ 70 mA at 3.8 V (≈ 66 mW per 1/4 W resistor).
1. **On battery, no VIN:** SYS vs BAT drop at the dummy load (expect ≤ 10 mV). VIN_DET node ≈ 0 V.
2. **USB-C in:** SYS ≈ 4.4–4.7 V; ammeter in the battery lead shows only charge current (no load share from the cell);
   VIN_DET node 2.8–3.4 V.
3. **Termination with load:** let it charge to full with the dummy load connected → STDBY LED must come on (the key
   O13 test; without the power path it would not).
4. **Unplug under load** (later repeat with the MCU at B3, brownout detector on, cell at ≈ 3.5 V): no reset; scope SYS
   if available. Do it twice: (a) pull the USB-C plug (fast), (b) **slide the base off the Qi pad slowly** (slow fade).
   Sim prediction (`sim/`, 2026-10-28): (a) SYS dips only ≈ 0.05–0.1 V; (b) SYS sits on the Q1 body diode at
   ≈ VBAT − 0.6 V for ≈ 5–8 ms (3V3 < 3.0 V at VBAT ≤ 3.7 V). If (b) resets the MCU, fit D3 (`schematics.md` §3.1).
5. Q1/D2 temperature after 30 min (both ≈ ambient expected). **Pass:** steps 1–4 as stated.

## B3 — Battery-powered MCU
1. **USB unplugged from SuperMini.** SYS (power-path output) → SuperMini 5V, TP4056 OUT− → GND. Ammeter in series in SYS.
2. Measure 3V3 rail; current: idle loop, BLE advertising, **light sleep** (the FSM idle mode). Repeat light sleep with the red power LED desoldered if runtime option C is chosen. **Pass:** 3V3 = 3.25–3.35 V. Record currents (they set the runtime, `schematics.md` §2.6).
   **LDO dropout under radio bursts:** feed SYS from a bench supply (or cell) at 3.4 / 3.5 / 3.6 V, BLE advertising +
   connected; scope the 3V3 minimum. Sim assumption (1 Ω dropout, 350 mA peak) predicts 3V3 ≈ 2.94 V at 3.4 V → this
   decides whether the 3.4 V SYS cutoff must rise to 3.5 V.
3. VIN_DET on GPIO20: reads HIGH with USB-C on the TP4056, LOW without.
4. SYS divider (2 × 10 kΩ) on GPIO1; calibrate ADC reading vs multimeter at 3 VBAT points (VIN absent).

## B4 — HX711 + load cell (USB power OK from here, battery disconnected)
1. HX711 VCC → 3V3, GND → GND, DT → GPIO7, SCK → **GPIO10**. 10 µF + 100 nF at HX711 VCC if available.
   Measure noise first **without**, then **with** the 100 nF across A+/A− (schematics §3.7); keep it if noise is not worse.
2. Load cell clamped by its fixed end (M5) to a rigid block; load hung/placed on the live end in the arrow direction. Leads twisted in pairs, cable clamped to the block ≤ 10 mm from the exit, nothing touching the live end.
3. Measure: raw-count noise (std. dev. of 100 samples, 10 Hz) with no load → convert to grams after calibration.
4. Calibrate with 0 / 100 / 250 / 500 / 750 g; check linearity (max deviation from fit).
5. Zero drift: no load, 30 min log. **Pass target:** noise ≤ 1 g rms, linearity ≤ 2 g (assumed targets — confirm with systems).

## B5 — MPU-6050
1. VCC → 3V3, SDA → GPIO4, SCL → GPIO5, INT → GPIO0. I²C scan → 0x68.
2. Log accel at rest (noise) and during tap / lift; verify INT fires on motion. Note axis orientation for CAD Part 4.

## B6 — WS2812B ring (from battery)
1. Ring VDD → **SYS** (on battery, VIN absent), GND → star point, DIN → 330 Ω → GPIO6. 470 µF + 100 nF at the ring feed.
   **Before B2b exists (Day 1):** VDD → TP4056 OUT+ instead of SYS, TP4056 USB-C unplugged, SuperMini on laptop USB with
   **nothing on its 5V pin**, OUT− ↔ SuperMini GND. VBAT ≤ 4.2 V keeps the 3.3 V DIN above V_IH.
2. Light one pixel, then the full ring at the brightness cap. Ammeter in VDD line: measure **all-off quiescent** and capped current.
3. Check reliable data at VBAT = 4.2 V (worst case for V_IH) and at 3.6 V. **Pass:** no flicker/wrong colours, capped current ≤ 150 mA.
4. Record the all-off quiescent current (confirms the runtime table, `schematics.md` §2.6). Option B (ring switch on
   GPIO21) was decided 2026-10-19: build Q2/Q3, verify RING_EN on/off, current with ring off ≤ 10 µA, RING_EN off at
   reset (10 kΩ gate pull-down, O35), and no flicker at switch-on. Scope SYS and 3V3 at the RING_EN rising edge:
   sim (`sim/ring_switch.cir`) predicts a µs SYS spike of 0.5–1 V with the rev C hard switch; if the MCU resets or 3V3
   dips below 3.0 V, fit the soft start (`schematics.md` §3.6). **Blocked until the FETs arrive.**

## B7 — Tare button
Switch GPIO3 → GND. Verify debounce (no double events over 50 presses) and short/long press discrimination.

## B8 — Qi wireless
1. TX powered per its marking. RX output open-circuit voltage at 0 mm gap.
2. Insert PLA plates of 1, 2, 3 mm between coils; RX output into TP4056 IN (USB-C unplugged), battery charging.
   Measure RX voltage + charge current per gap and lateral offset 0 / 5 / 10 mm.
3. After 30 min charging at 500 mA (system awake, ring off), IR/thermocouple: Qi RX PCB, coil, TP4056 IC, D1, cell surface,
   load-cell body, nearest PLA surface. Then repeat for a **full charge** (TC-P01, Qi case) in the closed printed base.
   **Pass:** charging stable at the planned Part 5 floor thickness; **cell ≤ 42 °C** (R11; ≥ 45 °C abort immediately);
   PLA contact ≤ 45 °C (PLA Tg ≈ 55–60 °C `assumed`); load cell ≤ 3 K above ambient (thermal guidance `schematics.md` §3.8).
4. **If a limit fails (PLA only, no ASA option):** apply in this order, re-test after each:
   a. **Lower charge current:** R_PROG 3 × 1 kΩ = 3.0 kΩ → 400 mA, or 4 × 1 kΩ = 4.0 kΩ → 300 mA (I = 1200 V / R_PROG,
      `datasheet`). Heat in TP4056 + cell scales ≈ with I; charge time rises from ≈ 2.5 h to ≈ 4 h (`assumed` CC+CV estimate).
   b. **Vents** in Part 5 at the TP4056 and Qi RX positions (outer wall, by the USB-C window).
   c. **Larger air gap:** heat sources ≥ 3 mm → ≥ 5 mm from the PLA wall and from the load cell/HX711.
   d. **Standoffs:** TP4056 and Qi RX PCB on standoffs (point contact) so the hot IC side faces air, not PLA.
   e. Last resort: Qi charging disabled / USB-C only (USB-C has no RX losses, ≈ 0.5–1.0 W less heat, §3.8).
   Report the chosen mitigation to mechanical (b–d are CAD changes) and to systems if the charge time changes.

## B9 — Integration & interference (the key test)
All subsystems on, battery-powered. Log HX711 noise/offset with: ring off/on (capped), BLE idle/connected,
Qi charging off/on (incl. zero drift during and 30 min after charging). Any condition that moves the zero by > 1 g or
raises noise → fix grounding/layout (or add a foil shield on the cell leads) before CAD freeze.
