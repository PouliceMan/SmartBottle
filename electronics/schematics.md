# SmartBottle — Schematics, Pin Map & Power

**Owner:** electronics-expert · **Last updated:** 2026-10-28 (rev C unchanged; SPICE/hand-check findings added to §3.1/§3.6,
rev D candidates D3 + ring soft start pending decision) · 2026-10-17 rev C: power path, VIN detect, ERM/LDR dropped, 500 mA charge
**§1 is the source of truth for the pin map.** `docs/interfaces.md` §2 and the firmware must mirror it.

Value tags: `datasheet` (manufacturer datasheet) · `listing` (DeviceMart listing) · `assumed` (not verified — bench
measurement requested) · `measured` (Stage 2 bench).

Not in the design (decided): 0.96" OLED (2026-10-12), piezo buzzer (silent product), CdS LDR and 1027 ERM motor
(2026-10-17), 74AHCT125 level shifter (not needed, §3.3).

---

## 1. Pin map — ESP32-C3 SuperMini (rev C)

### 1.1 Final map

| GPIO | Function | Dir | Circuit | Notes |
|---|---|---|---|---|
| **0** | MPU-6050 INT (motion wake) | in | GY-521 INT pin direct | ADC1_CH0, deep-sleep-wake capable (GPIO0–5). INT push-pull, active HIGH by default |
| **1** | Battery sense (SYS rail) | analog in | SYS → 100 kΩ → GPIO1 → 100 kΩ → GND, 100 nF GPIO1→GND | ADC1_CH1, 11 dB atten. Valid as battery voltage **only when VIN_DET = LOW** (§3.1). Bench: 2× 10 kΩ |
| **2** | *spare — do not load* | — | leave unconnected | **Strapping pin** (keep HIGH at reset) |
| **3** | Button (short = progress, long = tare) | in | switch to GND, internal pull-up | Active LOW. Deep-sleep-wake capable. Debounce ≥ 30 ms |
| **4** | I²C SDA | i/o | GY-521 SDA (4.7 kΩ pull-up on GY-521, `assumed`) | MPU-6050 at 0x68 is the only I²C device |
| **5** | I²C SCL | out | GY-521 SCL | 400 kHz |
| **6** | WS2812B DIN | out | 330 Ω series resistor at the ring end | No level shifter (§3.3). Drive LOW before the ring is unpowered |
| **7** | HX711 DOUT | in | direct | |
| **10** | HX711 PD_SCK | out | direct | |
| **20** | **VIN_DET** (external power present) | in | TP4056 IN+ → 1 kΩ + 10 kΩ → GPIO20 → 2 × 10 kΩ → GND | HIGH = Qi or USB-C present. Input at boot (UART0 RX), not strapping. New in rev C |
| **21** | **RING_EN** (ring switch, §3.6; fitted per O12 option B) | out | 1 kΩ → N-FET gate, 10 kΩ gate→GND | HIGH = ring powered. UART0 TX toggles during ROM boot → ring power blips harmlessly (no data). New in rev C |
| 8 | Onboard blue LED (active LOW) | out | on SuperMini | **Strapping pin.** Status LED only; nothing external |
| 9 | BOOT button | — | on SuperMini | **Strapping pin.** Do not use |
| 18 / 19 | USB D− / D+ | — | native USB-Serial-JTAG | Do not use (kills flashing/serial) |

Power pins: **5V pin ← SYS rail** (power-path output, §3.1), 3V3 pin → sensor rail, GND → star point (§3.4).

### 1.2 Changes vs earlier revisions and why

| Old | Rev C | Reason |
|---|---|---|
| Rev A GPIO2 = buzzer | spare, unloaded | Silent product; GPIO2 is a strapping pin |
| Rev A GPIO8 = HX711 PD_SCK | GPIO10 | GPIO8 is strapping + carries the onboard LED |
| Rev A GPIO10 = ERM gate | — | ERM dropped (decision 2026-10-17) |
| Rev A GPIO0 = LDR | MPU-6050 INT | LDR dropped; GPIO0 is a deep-sleep-wake pin |
| Rev B GPIO20/21 spare | VIN_DET / RING_EN | Power path (O13) needs external-power detection; ring switch option (O12) |
| Rev B divider on VBAT | divider on SYS | With the power path the load sees SYS, not the cell |

Why VIN_DET is digital and not read from the GPIO1 ADC: on Qi the SYS rail can be as low as ≈ 4.15–4.3 V
(5 V − two Schottky drops), which overlaps a full cell (4.2 V). A threshold on SYS cannot tell "charging" from "full".

### 1.3 ESP32-C3 pin rules used (`datasheet`, ESP32-C3 datasheet / ESP-IDF docs)
- Strapping pins **GPIO2, GPIO8, GPIO9** are sampled at reset. No external pull-down or load on them.
- **GPIO18/19** are the native USB pins — using them breaks flashing and the serial monitor.
- **ADC1 = GPIO0–4** (ADC2 unusable with radio on). 11 dB attenuation: usable to ≈ 2.5 V.
- **Deep-sleep GPIO wake only on GPIO0–5** → button (3) and IMU INT (0). Light sleep (the chosen idle mode) can wake on any GPIO.
- Absolute max input voltage VDD + 0.3 V ≈ 3.6 V (`datasheet`, verify table) → VIN_DET divider sized ≤ 3.42 V at 5.3 V in.

---

## 2. Power budget

### 2.1 Assumptions
- Cell TW102050, 1000 mAh, **VBAT = 3.0–4.2 V** (`listing`). No boost converter, no 5 V rail in the product.
- **SYS rail** (power-path output, §3.1): on battery SYS = VBAT − I·R_DS(on) (≤ 50 mV); on external power SYS ≈ 4.15–4.7 V.
- ESP32-C3 + sensors on the SuperMini's onboard LDO (ME6211-class, 500 mA, `assumed` — read marking). Ring on SYS.

### 2.2 Per-load currents

| Load | Rail | Typical | Peak | Tag |
|---|---|---|---|---|
| ESP32-C3 active, radio off, 80–160 MHz | 3V3 | ≈ 20–25 mA | — | assumed (datasheet order of magnitude) |
| ESP32-C3 BLE advertising/connected (average) | 3V3 | 20–40 mA awake; ≈ 0.5–2 mA averaged in light sleep | ≈ 335 mA Wi-Fi TX; BLE TX lower | datasheet (peak) / assumed (avg) |
| ESP32-C3 light sleep (chip) | 3V3 | ≈ 0.13 mA | — | datasheet (verify table) |
| SuperMini overhead (LDO Iq + red power LED) | SYS | 1–3 mA | — | assumed — **dominates sleep; measure** |
| HX711 + bridge (1 kΩ at ≈ 3.2 V) | 3V3 | 1.5 + 3.3 mA | < 1 µA powered down | datasheet / Ohm's law |
| MPU-6050 + GY-521 regulator/LED | 3V3 | 3.9 mA + ≈ 1 mA; low-power accel wake mode tens of µA | — | datasheet / assumed |
| WS2812B ring, **all pixels off** | SYS | 12–24 mA | — | assumed (~0.5–1 mA/pixel) — **measure B6** |
| WS2812B ring, capped animation | SYS | 30–60 mA | **≤ 150 mA** (firmware cap) | assumed |
| WS2812B full white, uncapped | SYS | — | ≈ 1.44 A | rule of thumb — never allowed |
| SYS divider (2 × 100 kΩ) | SYS | 21 µA | — | Ohm's law |

### 2.3 WS2812B brightness cap (firmware requirement)
- Hard cap: **total ring current ≤ 150 mA** (brightness ≤ 64/255 **and** a power limiter, e.g. FastLED
  `setMaxPowerInVoltsAndMilliamps(4, 150)`). Prefer single-channel colours, not white.
- **Ring off while VIN_DET = HIGH.** Reason (rev C): on external power SYS ≈ 4.4–4.7 V on USB, so V_IH = 0.7 × SYS
  ≈ 3.1–3.3 V ≥ the 3.3 V GPIO high → data is unreliable. (Charge termination is no longer the reason — §3.1 fixes that.)
- **Ring off below SYS = 3.5 V** (WS2812B VDD min 3.5 V, `datasheet`).

### 2.4 Can the SuperMini LDO feed the ring? **No.**
3.3 V < WS2812B VDD min; ring current spikes would land on the HX711 supply; LDO dissipation ≈ 0.45 W at peak.

### 2.5 Charging — **500 mA, decided 2026-10-17**
- TP4056: I_BAT = 1200 V / R_PROG (`datasheet`). Module default R_PROG = 1.2 kΩ → 1 A (`listing`).
- **R_PROG = 2.4 kΩ → 500 mA (0.5 C)**. Kit-only fallback: 1 kΩ + 1 kΩ + 330 Ω in series = 2.33 kΩ → 515 mA. Swap: bench step B2.
- Charge time ≈ 2.5 h (estimate). Termination at I_PROG/10 = **50 mA** (`datasheet`) — now unaffected by the system
  load thanks to the power path (§3.1).

### 2.6 Runtime estimate (O12) — decides the ring switch

**Assumptions (all `assumed`, refine with B3/B6 measurements):** usable capacity 850 mAh (1000 mAh, 3.4 V cutoff,
15 % derating for age/temperature). Idle = light sleep, BLE advertising at a long interval, IMU in low-power
wake-on-motion, HX711 powered down. Day profile: 8 drinks × 15 s awake + 3 s ring at 50 mA; 4 button presses × 3 s ring;
20 false wakes × 3 s; 2 BLE syncs × 30 s at 40 mA; 144 sanity weighings × 1 s (every 10 min). Active energy ≈ **4 mAh/day**
→ negligible; **the sleep floor sets the runtime.**

| Option | Sleep floor (low–mid–high) | mAh/day (mid) | Runtime (high–mid–low current) |
|---|---|---|---|
| **A** Ring always powered (no switch) | 14 – 22 – 31 mA | ≈ 530 | **1.2 – 1.6 – 2.5 days** |
| **B** Ring P-FET switch (§3.6) | 2.1 – 4.1 – 6.6 mA | ≈ 100 | **5 – 8 – 16 days** |
| **C** B + remove red power LEDs on SuperMini and GY-521 | 0.7 – 1.2 – 2.2 mA | ≈ 33 | **15 – 26 – 40 days** |

**Decided 2026-10-19 (O12): option B** (ring power switch, RING_EN on GPIO21, ≈ 8 days). Option C not chosen.
"Charge every night on the Qi pad" → option A is acceptable. Script that produced these numbers: report of 2026-10-17
(Python, mid case = 18 mA ring, 1 mA MCU+BLE, 2 mA SuperMini, 1.1 mA GY-521).

---

## 3. Circuit notes

### 3.1 Power path with load sharing (O13) — **P-MOSFET + Schottky**
```
Qi RX 5V ──►|── D1 1N5819 ──┐
                            ├── IN+ node ──┬── TP4056 IN+ ── (CC/CV 500 mA) ── BAT(=OUT+) ── TW102050 (own PCM)
USB-C (on TP4056) ──────────┘              │                                         │
                                           │                                     Q1 drain
                            R_PD 1 kΩ ─────┤── Q1 gate (AO3401A-class P-FET)         │ (body diode BAT→SYS)
                                 │         │                                     Q1 source
                                GND        └──►|── D2 1N5819 ───────────────────────┴──► SYS rail
                                           └── 1 kΩ + 10 kΩ ── GPIO20 (VIN_DET) ── 2 × 10 kΩ ── GND
SYS ──► SuperMini 5V pin (LDO → 3V3) · ring VDD (+470 µF + 100 nF) · 100k/100k divider → GPIO1
GND return of everything = TP4056 OUT− (= IN−, `assumed`, verify B0.4)
```
**How it works:** external power present → gate = IN+ ≈ 4.6–5.0 V ≥ source (SYS) → Q1 off; the system runs from IN+
through D2; the cell only sees the TP4056 charge current, so the charger terminates at 50 mA normally. External
power removed → R_PD pulls the gate to GND → V_GS = −VBAT → Q1 fully on, cell feeds SYS. Q1's body diode
(drain = BAT, source = SYS) bridges the switchover gap.

**Why this and not a power-path module (e.g. MCP73871 board):** 3 parts + 4 resistors, keeps the ordered TP4056 and its
CAD pocket, no new order/delivery before Stage 2, fits on a small perfboard next to the TP4056. A module would change
the mechanical envelope and cost ≈ ₩20–30k (`assumed`).
**Why not a plain diode-OR of the battery:** a Schottky in the battery path drops 0.3–0.4 V → the 3.4 V cutoff would
trigger at a cell voltage of ≈ 3.75 V and waste roughly half the capacity. The P-FET drops millivolts.

| Ref | Part | Requirement | Notes |
|---|---|---|---|
| Q1 | AO3401A (or SI2301 / DMG2305UX class) | P-ch, V_DS ≤ −20 V, I_D ≥ 2 A, V_GS(th) −0.5 to −1.3 V, **R_DS(on) ≤ 0.1 Ω at V_GS = −2.5 V** | `datasheet` class values — check the actual part's table. SOT-23: SOT-23→DIP adapter or dead-bug |
| D2 | 1N5819 (1 A, 40 V Schottky) | V_F ≈ 0.3 V at 0.1 A | `datasheet` typical curve — measure |
| D1 | 1N5819 | Qi → IN+ OR-ing, blocks USB-C backfeed into Qi RX | carries charge + system current (≈ 0.6 A, V_F ≈ 0.45 V) |
| R_PD | 1 kΩ (kit) | Gate pull-down; fast switchover (τ ≈ C_IN × 1 kΩ ≈ 10 ms, C_IN ≈ 10 µF `assumed`) | Costs 5 mA from VIN only while charging |
| VIN_DET divider | 1 kΩ + 10 kΩ top / 2 × 10 kΩ bottom (all kit) | GPIO20: 2.84 V at 4.4 V in, 3.42 V at 5.3 V in | V_IH = 0.75 × 3.3 V = 2.48 V (`datasheet`, verify). Sim corners: 2.59 V (Qi 4.75 V, 0.25 Ω, worst diode, 350 mA burst; +0.12 V margin) to 3.55 V (USB-C 5.5 V; only 0.05 V under 3.6 V). Source impedance 7.1 kΩ limits clamp current if a charger overshoots |

**Voltage drop and the 3.4 V cutoff:** I × R_DS(on), with R_DS(on) ≤ 0.1 Ω (conservative at V_GS ≈ −3.4 V):
typical 50–110 mA → **5–11 mV**; worst burst 0.335 A radio + 0.15 A ring ≈ 0.5 A → **≈ 50 mV** for milliseconds.
The firmware measures SYS (after Q1), so the 3.4 V cutoff already includes the drop: it fires at a cell voltage of
≈ 3.41 V instead of 3.40 V — **negligible (< 1 % of capacity)**. Keep the cutoff at **3.4 V on SYS under load**; no change.

**Switchover dip (simulated 2026-10-28, `electronics/sim/`; all device values `assumed`, see `sim/README.md`):**
- *Fast unplug (USB-C pulled):* the charging TP4056 empties C_IN within µs, so the Q1 gate drops below SYS early → dip
  only ≈ 0.05–0.1 V. Passes for VBAT ≥ 3.7 V.
- *Slow fade (Qi lost while the base is lifted, ≈ 1 ms ramp):* IN+ stays ≈ VBAT and decays with R_PD·C_IN ≈ 10 ms, so
  SYS rests on the Q1 body diode at **≈ VBAT − 0.6 V for ≈ 5–8 ms**. 3V3 min: 2.80 V at VBAT 3.4 V, 2.90–2.94 V at 3.7 V,
  3.15 V at 4.2 V (with a 350 mA TX burst at the moment of loss) → **below the 3.0 V VDD spec for VBAT ≤ 3.7 V**.
- **Proposed fix D3 (pending decision, rev D candidate):** a Schottky across Q1, anode BAT, cathode SYS (third 1N5819).
  Dip becomes ≈ VBAT − 0.3 V: 3V3 min 3.01 V at 3.7 V, 2.90–2.94 V at 3.4 V. Cost: ≈ 3–4 µA reverse leakage SYS → BAT on
  external power (model Is at 25 °C; rises with temperature), irrelevant against the 50 mA termination.
  R_PD 1 kΩ → 470 Ω alone does not help (sim). Bench B2b.4 decides.
- *Steady bursts at the cutoff:* with the assumed 1 Ω LDO dropout, a 350 mA burst at VBAT 3.4 V gives 3V3 ≈ 2.94 V. If B3
  confirms it, raise the SYS cutoff to **3.5 V** (needs VBAT ≥ 3.46 V for 3V3 ≥ 3.0 V at 350 mA).

**Other consequences:** SuperMini 5V pin sees up to 4.7 V on USB (within LDO input range, `assumed` ≤ 6 V). Battery %
cannot be read while VIN_DET = HIGH (SYS ≠ VBAT) → firmware shows "charging", reads VBAT after unplug.

### 3.2 Backfeed hazard (O14, unchanged)
Unverified whether the SuperMini has a diode between USB VBUS and its 5V pin. **Until B0.6 clears it, never connect
SuperMini USB while SYS feeds the 5V pin.** LDO dropout (`assumed` ≈ 0.1 V at 100 mA) → 3V3 in regulation down to SYS ≈ 3.4 V.

### 3.3 WS2812B data level — no level shifter
- V_IH = 0.7 × VDD (`datasheet`). On battery SYS ≤ 4.2 V → V_IH ≤ 2.94 V < 3.3 V. **Direct drive works on battery.**
  On external power it does not (§2.3) → ring off while VIN_DET = HIGH.
- 330 Ω series at ring DIN; 470 µF (≥ 6.3 V) + 100 nF on SYS at the ring feed (`assumed` lab bin).

### 3.4 Grounding
- Star ground at the TP4056 OUT− pad: separate returns for (a) ring, (b) SuperMini, (c) HX711 + load cell.
- AGND/DGND link via ferrite bead or 0 Ω at the star point (wire on the bench).

### 3.5 Button
Kit 12 × 12 mm tactile switch to GND on GPIO3, internal pull-up. Firmware debounce (bounce < 10 ms `assumed`, verify B7).
Short press = ring shows today's progress ≈ 3 s; long press = tare.

### 3.6 Ring power switch (fitted: runtime option B decided 2026-10-19, §2.6)
```
SYS ── 470 µF + 100 nF ──┬── Q2 source (AO3401A-class P-FET)
                         ├── 10 kΩ gate pull-up (Q2 off by default)
                         │   Q2 gate ── Q3 drain (2N7002-class N-FET); Q3 source = GND
                         │   GPIO21 ── 1 kΩ ── Q3 gate ── 10 kΩ ── GND
                         └── Q2 drain ── ring VDD (+ 10 µF + 100 nF at the ring)
```
- GPIO cannot drive Q2 directly: gate must reach SYS (up to 4.7 V) to switch off. Q3 does the level shift.
- 470 µF stays **before** the switch → no inrush into a big cap at switch-on (only 10 µF after it).
- Firmware: drive GPIO6 LOW before RING_EN goes LOW (else DIN back-powers the ring through its input clamp).
- Q2 drop at 150 mA ≤ 15 mV → no effect on V_IH or the 3.5 V ring floor (sim: 9–14 mV). Q2 V_GS = −SYS + mV → fully
  enhanced even at SYS = 3.0 V (−2.98 V vs the −2.5 V R_DS(on) rule point). Q3 sinks ≫ the 0.47 mA pull-up current even
  at V_GS(th) = 2.5 V.
- **Inrush (simulated 2026-10-28, `sim/ring_switch.cir`):** the hard switch charges the 10 µF ring cap in ≈ 2 µs with a
  9–21 A peak (no wiring inductance modelled) → **SYS spike of 0.5–1.0 V through the 470 µF ESR** (0.1 Ω `assumed`).
  Charge sharing alone is only 60–90 mV. Real wiring inductance and the SuperMini 3V3 output cap soften this; bench B6.4
  decides.
- **Proposed soft start (pending decision, rev D candidate):** R_PU 10 kΩ → **100 kΩ**, add **10 kΩ** between the Q3
  drain and the Q2 gate, add **4.7 nF** Q2 gate → drain (Miller cap). Sim: inrush 0.28–0.51 A, SYS droop ≤ 63 mV, ramp
  ≈ 0.1 ms, Q2 V_GS(on) = −0.91·SYS (−2.71 V at SYS 2.99 V, still past −2.5 V), ring rail off within 4 ms of RING_EN
  LOW. Off-state is unchanged (gate pulled to SYS); on-state pull-up current drops to ≈ 40 µA.

### 3.7 HX711 analog front end (O16)
- HX711 on 3V3; 10 µF + 100 nF at module VCC/GND (`assumed` lab bin). Gain 128, RATE = 10 SPS.
- Sensitivity ≈ 1 mV/V × ≈ 3.2 V excitation → **≈ 3.2 µV/g** (`listing` + assumed AVDD).
- **Input filter: one 100 nF capacitor (C0G/film preferred, X7R acceptable) directly across A+/A− at the HX711 pins.**
  No added series resistors: the bridge's own output resistance (≈ 1 kΩ, `assumed`) is the R → f_c ≈ 1/(2π·1 kΩ·100 nF)
  ≈ 1.6 kHz; ≈ 37 dB attenuation at the Qi switching frequency (≈ 110–205 kHz, `assumed` Qi band) and much more at
  BLE 2.4 GHz. Settling τ = 0.1 ms ≪ 100 ms sample period → no effect on 10 SPS readings.
  *Why it is warranted even at 10 SPS:* the HX711's sinc filter rejects 50/60 Hz, but it cannot reject interference
  near its modulator clock (aliasing) or RF rectified in the PGA input. No common-mode caps (mismatch converts
  common-mode noise into differential error).
- **Cable rules:**
  1. Shorten the cell leads to the shortest length that reaches the HX711 (target ≤ 80 mm; module ≤ 50 mm from the
     fixed end). Do not coil excess wire (loop area picks up the Qi field). Calibrate after final wiring.
  2. Twist A+/A− as one pair and E+/E− as a second pair (≈ 1 twist per 10–15 mm), then twist the pairs together.
     Route away from the Qi coil, the ring feed and D1/D2. Shield (foil, grounded at HX711 end only) only if B9 shows Qi pickup.
  3. **Strain relief at the fixed end:** clamp the cable to Part 4/5 within ≤ 10 mm of where it exits the cell's fixed
     (M5) block. No wire may touch or span to the live (M4) end, Part 1, or anything floating; ≥ 2 mm clearance
     from the live end and its overload stop. Do not glue onto the gauge potting.
  4. Final build: solder the leads to the HX711 pads (no Dupont contacts in the signal path).

### 3.8 Thermal (O18)
**Heat while charging on Qi at 500 mA** (system awake, ring off; `assumed` unless noted):

| Source | Estimate | Basis |
|---|---|---|
| TP4056 linear drop (V_IN − V_BAT) × 0.5 A | 0.25–0.75 W (≈ 0.4–0.6 W typical) | `datasheet` law; V_IN 4.6–5.0 V, V_BAT 3.5–4.1 V |
| Qi RX module losses | 0.5–1.0 W | 3 W output at 75–85 % efficiency, `assumed` (no datasheet) |
| D1 Schottky (0.6 A × 0.45 V) | ≈ 0.27 W | `datasheet` typical V_F |
| System (LDO + MCU + D2) | ≈ 0.2–0.3 W | §2.2 |
| Cell I²R | ≈ 0.05 W | assumed R_int 0.1–0.2 Ω |
| **Total inside the base** | **≈ 1.3–2.0 W** | (at 1 A charging the TP4056 alone would be 0.5–1.5 W) |

Enclosure estimate: effective outer area ≈ 0.012–0.020 m² (tumbler on top, Qi pad underneath), combined
h ≈ 10 W/m²K → **ΔT_air ≈ 6–17 K**; local hot spots on the TP4056 IC and the Qi RX PCB much higher
(the TP4056 throttles itself at ≈ 120 °C die, `datasheet`). The Qi pad also warms the floor from below.
**Verdict: no conductive thermal pad.** A conductive pad toward the load cell would carry heat *into* it (gradients
across the bridge drift the zero). What is needed is **insulation of the load cell + HX711 from the heat sources, and
venting of the heat sources**:
1. ≥ 3 mm air gap (or a PLA wall, k ≈ 0.13 W/m·K) between {Qi RX PCB, TP4056, D1/D2} and {load cell, HX711}.
2. TP4056 IC side faces air, ≥ 2 mm from any PLA; place it at the outer wall by its USB-C window with vent slots.
3. No metal heat spreader within the Qi coil footprint (eddy heating, foreign-object shutdown). Keep the aluminium load
   cell outside the coil footprint (≥ 10 mm from the coil edge, `assumed` rule — check B9).
4. LiPo over the coil: only behind the coil's ferrite sheet (pouch foil heats in the field) and with ≥ 1 mm air/PLA gap.
5. Bench B8: all printed parts are PLA (2026-10-26, no ASA); PLA Tg ≈ 55–60 °C (`assumed`, generic) → PLA contact
   ≤ 45 °C. Cell surface ≤ 42 °C over a full charge (R11 / TC-P01); ≥ 45 °C = abort (general Li-ion charge window,
   `assumed` — no cell datasheet). If either fails: lower R_PROG current (400/300 mA), vents, larger gap, PCB standoffs,
   last resort USB-C-only charging (bench plan B8.4).
6. Firmware: weigh with reduced confidence while charging and for ≈ 30 min after (thermal settling) — confirm at B9.

---

## 4. Stage 2 bench plan
See `electronics/bench_test_plan.md`.
