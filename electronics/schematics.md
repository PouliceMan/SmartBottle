# SmartBottle — Schematics, Pin Map & Power

**Owner:** electronics-expert · **Last updated:** 2026-11-03: **Tier 0 = rev Z** (zero purchase: system on TP4056 OUT,
no power path, no ring switch, stock 1 A charging, USB-C only). Rev C power path, ring switch and rev D (D3 + soft start)
are kept below, labelled **Tier 2**. · 2026-10-28 SPICE findings (§3.1/§3.6) · 2026-10-17 rev C.
**§1 is the source of truth for the pin map.** `docs/interfaces.md` §2 and the firmware must mirror it.

**Tiers (PROJECT_STATE §2.5):** Tier 0 (by 2026-12-01) is built only from parts already in hand, with wires soldered to module
pads/headers and no fine-pitch SMD work. Tier 2 needs P-FETs, a 2N7002, 1N5819s and SOT-23 work.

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
| **1** | Battery sense (SYS rail) | analog in | SYS → 100 kΩ → GPIO1 → 100 kΩ → GND, 100 nF GPIO1→GND | ADC1_CH1, 11 dB atten. Valid as battery voltage **only when VIN_DET = LOW** (§3.1). **Tier 0 (decided 2026-11-30):** R6 10 kΩ top + R7 10 kΩ bottom (≈ 0.2 mA at 3.9 V, 5 kΩ source; drain only while the battery switch is ON). Same on the bench |
| **2** | *spare — do not load* | — | leave unconnected | **Strapping pin** (keep HIGH at reset) |
| **3** | Button (short = progress, long = tare) | in | switch to GND, internal pull-up | Active LOW. Deep-sleep-wake capable. Debounce ≥ 30 ms |
| **4** | I²C SDA | i/o | GY-521 SDA (4.7 kΩ pull-up on GY-521, `assumed`) | MPU-6050 at 0x68 is the only I²C device |
| **5** | I²C SCL | out | GY-521 SCL | 400 kHz |
| **6** | WS2812B DIN | out | 330 Ω series resistor at the ring end | No level shifter (§3.3). Drive LOW before the ring is unpowered |
| **7** | HX711 DOUT | in | direct | |
| **10** | HX711 PD_SCK | out | direct | |
| **20** | **VIN_DET** (external power present) | in | TP4056 IN+ → 2 × 10 kΩ → GPIO20 → 3 × 10 kΩ → GND (Tier 0, k = 0.600, 2026-11-30; rev C/Qi: 1 k + 10 k / 2 × 10 k, §3.1.1) | HIGH = Qi or USB-C present. Input at boot (UART0 RX), not strapping. New in rev C |
| **21** | **RING_EN**: **Tier 0: unconnected, reserved.** Tier 2: ring switch §3.6 | out | Tier 2: 1 kΩ → N-FET gate, 10 kΩ gate→GND | HIGH = ring powered. UART0 TX toggles during ROM boot → ring power blips harmlessly (no data). Firmware: no-ring-switch build flag in Tier 0 |
| 8 | Onboard blue LED (active LOW) | out | on SuperMini | **Strapping pin.** Status LED only; nothing external |
| 9 | BOOT button | — | on SuperMini | **Strapping pin.** Do not use |
| 18 / 19 | USB D− / D+ | — | native USB-Serial-JTAG | Do not use (kills flashing/serial) |

Power pins: **5V pin ← SYS rail** (Tier 0 rev Z: SYS = TP4056 OUT+ = VBAT; Tier 2: power-path output, §3.1), 3V3 pin →
sensor rail, GND → star point (§3.4).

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
- Absolute max input voltage VDD + 0.3 V ≈ 3.6 V (`datasheet`, verify table) → VIN_DET divider sized ≤ 3.3 V at 5.5 V in (Tier 0: k = 0.600 → 3.30 V nominal, 3.43 V at ±5 % worst case).

---

## 2. Power budget

### 2.1 Assumptions
- Cell TW102050, 1000 mAh, **VBAT = 3.0–4.2 V** (`listing`). No boost converter, no 5 V rail in the product.
- **SYS rail, Tier 0 (rev Z, §3.1):** SYS = TP4056 OUT+ = VBAT minus the FS8205A protection-FET drop (a few tens of mV,
  `assumed`), **≤ 4.2 V at all times, also while charging**.
- **SYS rail, Tier 2 (rev C power path, §3.1):** on battery SYS = VBAT − I·R_DS(on) (≤ 50 mV); on external power SYS ≈ 4.15–4.7 V.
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
| SYS divider, Tier 2 (2 × 100 kΩ) | SYS | 21 µA | — | Ohm's law |
| SYS divider, Tier 0 (10 k + 10 kΩ, 2026-11-30) | SYS | ≈ 0.2 mA at 3.9 V (≈ 0.4 % of the 43–62 mA run load; 0 with the switch OFF) | — | Ohm's law |
| VIN_DET divider (only while USB-C is plugged in) | IN+ | ≈ 0.1 mA at 5 V | — | Ohm's law (50 kΩ, Tier 0) |

### 2.3 WS2812B brightness cap (firmware requirement)
- Hard cap: **total ring current ≤ 150 mA** (brightness ≤ 64/255 **and** a power limiter, e.g. FastLED
  `setMaxPowerInVoltsAndMilliamps(4, 150)`). Prefer single-channel colours, not white.
- **Ring off while VIN_DET = HIGH** (both tiers; the reason differs):
  - *Tier 0 (rev Z):* the ring hangs on the charger output. Any ring current adds to what the TP4056 sees, so the charger
    would not terminate (§3.1 rev Z, load ≤ 50 mA while charging). Data level is fine in rev Z because SYS ≤ 4.2 V.
  - *Tier 2 (rev C):* on external power SYS ≈ 4.4–4.7 V on USB, so V_IH = 0.7 × SYS ≈ 3.1–3.3 V ≥ the 3.3 V GPIO high →
    data is unreliable.
- **Ring off below SYS = 3.5 V** (WS2812B VDD min 3.5 V, `datasheet`).

### 2.4 Can the SuperMini LDO feed the ring? **No.**
3.3 V < WS2812B VDD min; ring current spikes would land on the HX711 supply; LDO dissipation ≈ 0.45 W at peak.

### 2.5 Charging — **stock 1 A, USB-C only (decided 2026-11-03; supersedes the 2026-10-17 500 mA decision)**
- TP4056: I_BAT = 1200 V / R_PROG (`datasheet`). Module "4056 V107" default R_PROG = 1.2 kΩ → **1 A = 1C** (`listing`;
  verify the "122" marking at B2.1). **No R_PROG swap:** it is 0603-size, beyond the team's tools.
- Termination at I_PROG/10 = **100 mA** (`datasheet`). Pre-charge below ≈ 2.9 V at I_PROG/10 (`datasheet`, verify).
  Recharge restarts at ≈ 4.05 V (`datasheet` typical, verify).
- Charge time ≈ 1.2–1.5 h from the 3.4 V cutoff (`assumed` CC + CV estimate). From the measured 3.93 V rest ≈ 1 h.
- **Input:** USB-C wall charger rated **≥ 2 A at 5 V**. The TP4056 has no input current limit; a laptop port (0.5–0.9 A)
  sags or trips. If a C-to-C cable gives no 5 V, the module may lack CC resistors → use an A-to-C cable (verify B0.4).
- **Qi charging is Tier 2.** At 1 A the Qi RX would carry 1.0 A + system ≈ 1.04–1.12 A > its 1 A rating (`listing`), and D1
  (1N5819, 1 A average, `datasheet`) would be at its limit. Heat in the base 2.2–3.8 W (§3.8) → R20 fails.
- Conditions (decision log 2026-11-03): first charge supervised with a temperature log, **stop at cell ≥ 42 °C** (R11);
  weighing locked while charging. Fallback: 0.5 A current-limited bench supply on the input, or an R_PROG swap by a
  skilled helper (practise on the spare TP4056 module first).
- Cell: TW102050 label 3.7 V 1000 mAh 3.7 Wh, KC, **no charge-current rating** → 1C is a generic pouch-LiPo maximum,
  `assumed`, not a datasheet value.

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
**2026-11-03: Tier 0 builds option A** (no ring switch, zero purchase): ≈ 1.2–2.5 days, charge nightly. R18 is relaxed for
Tier 0 to "measure and report, target ≥ 1 day" (PROJECT_STATE §2.5). Option B returns in Tier 2.
**Warning, Tier 0 MVF build (BLE and sleep off, MCU always awake):** the table above assumes light sleep. Always awake:
MCU 20–25 mA + HX711 + bridge ≈ 4.8 mA (if sampled continuously) + GY-521 ≈ 5 mA + SuperMini 1–3 mA + ring all-off
12–24 mA ≈ **43–62 mA → 850 mAh lasts ≈ 14–20 h, below the 1-day target** (all `assumed`). To reach ≥ 1 day: 80 MHz CPU,
`delay()`-paced loop (saving `assumed`, measure), leave the GY-521 unpowered if the IMU is not used, or enable light sleep (Tier 1). Measure at B3.
"Charge every night on the Qi pad" → option A is acceptable. Script that produced these numbers: report of 2026-10-17
(Python, mid case = 18 mA ring, 1 mA MCU+BLE, 2 mA SuperMini, 1.1 mA GY-521).

---

## 3. Circuit notes

### 3.1 Power architecture

#### 3.1.0 Tier 0 — rev Z, zero purchase (decided 2026-11-03, build this)
```
                 USB-C (≥ 2 A wall charger) ── TP4056 "4056 V107" (stock 1 A, DW01A + FS8205A)
                                                │ IN+ pad ── 2 × 10 kΩ ── GPIO20 (VIN_DET) ── 3 × 10 kΩ ── GND
TW102050 ── B+ / B− ────────────────────────────┤
                                                │ OUT+ = SYS (= VBAT, ≤ 4.2 V) ──┬── SuperMini 5V pin (LDO → 3V3 → HX711, GY-521)
                                                │                                ├── ring VDD (220 µF + 100 nF at the ring feed)
                                                │                                └── 10 kΩ ── GPIO1 ── 10 kΩ ── GND (+100 nF)
                                                └ OUT− = star ground (ring and SuperMini return separately; HX711 via SuperMini, §3.4)
GPIO6 ── 330 Ω ── ring DIN · GPIO21 not connected (reserved) · Qi RX not wired in (Tier 2)
```
**Diagrams:** [block diagram](diagrams/rev_z_overview.svg) · [full wiring](diagrams/rev_z_full_wiring.svg) · [harness on the CAD v4.4 plans](diagrams/rev_z_harness_plan.svg) (every wire and passive on the Part 5 / Part 4 plans, with the opening each wire uses; generated by `diagrams/make_rev_z_harness_plan.py`) (PNG 2× renders alongside). If they ever disagree with this file, the text here wins.
**Parts:** all in hand (DeviceMart order + kit resistors 330 Ω / 1 kΩ / 10 kΩ + 100 nF / 10 µF / 220 µF). No FET, no diode.
**Assembly:** wires soldered to the TP4056 pads (B+, B−, OUT+, OUT−, and the IN+/VBUS pad or the USB-C VBUS test point for
VIN_DET; identify at B0.4). No SMD parts are added or removed.

**How it works and what it costs:**
- The system load hangs on the charger output. The TP4056 sees cell + system current, and it terminates when the
  **total** falls below 100 mA. Rule: **average system load ≤ 50 mA while VIN_DET is HIGH** (ring off, HX711 powered down;
  serial/BLE allowed). The charger then terminates at a cell current of ≈ 50–70 mA, so the cell ends close to full. With a
  load > 100 mA it would never terminate and would hold the cell at 4.2 V indefinitely.
- After termination the system runs from the cell. The cell falls to the ≈ 4.05 V recharge threshold, and the charger
  restarts. This **micro-cycling between ≈ 4.05 and 4.2 V while plugged in is accepted for the prototype** (few cycles).
- SYS ≤ 4.2 V at all times → the 3.3 V WS2812B data meets V_IH = 0.7 × VDD even while charging (better than rev C).
- VIN_DET (resistors only, 20 k / 30 k since 2026-11-30): 4.75–5.5 V on IN+ → 2.85–3.30 V on GPIO20; ±5 % resistor worst
  case 2.74 V (still ≥ V_IH 2.48 V) to 3.43 V (≤ 3.6 V abs max). The old 1 k + 10 k / 2 × 10 k gave 3.55 V nominal and
  up to 3.67 V at worst-case tolerance, over the limit. (Old text: only 0.05 V margin
  at 5.5 V; do not use chargers above 5.5 V).
- GPIO1 does **not** read the rest voltage while charging (it reads the CV voltage) → firmware shows "charging" and reads
  VBAT after unplugging, same as rev C.
- **Lost vs rev C:** ≈ 8-day runtime (ring quiescent always on, §2.6), Qi charging, seamless supply handover (none needed).
- **Backfeed (O14) is still a hazard:** if the SuperMini has a VBUS → 5V diode, laptop USB would push ≈ 4.7 V straight into
  the cell through OUT+, bypassing the charger. **Rule: flash only with the battery switch OFF** until B0.6 proves otherwise.

#### 3.1.1 Tier 2 — rev C power path with load sharing (O13) — **P-MOSFET + Schottky** (not built in Tier 0)
Rev C was designed for 500 mA charging. **At the stock 1 A, the Qi input fails:** D1 would carry ≈ 1.1 A, above the 1N5819's
1 A rating, and the RX would be overloaded (§2.5). Tier 2 therefore needs an R_PROG swap to ≤ 0.5 A, or a ≥ 2 A Schottky for D1
plus a Qi RX rated above 1 A.
```
Qi RX 5V ──►|── D1 1N5819 ──┐
                            ├── IN+ node ──┬── TP4056 IN+ ── (CC/CV, see §2.5) ── BAT(=OUT+) ── TW102050 (own PCM)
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
through D2; the cell only sees the TP4056 charge current, so the charger terminates normally (I_PROG/10). External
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
| D1 | 1N5819 | Qi → IN+ OR-ing, blocks USB-C backfeed into Qi RX | carries charge + system current (≈ 0.6 A at 500 mA charging; ≈ 1.1 A at the stock 1 A = over its 1 A rating, Tier 2 blocker) |
| R_PD | 1 kΩ (kit) | Gate pull-down; fast switchover (τ ≈ C_IN × 1 kΩ ≈ 10 ms, C_IN ≈ 10 µF `assumed`) | Costs 5 mA from VIN only while charging |
| VIN_DET divider (rev C / Qi only; Tier 0 uses 20 k / 30 k, whose k = 0.600 would put the 2.59 V Qi sim corner at ≈ 2.41 V < V_IH, so re-check before Tier 2) | 1 kΩ + 10 kΩ top / 2 × 10 kΩ bottom (all kit) | GPIO20: 2.84 V at 4.4 V in, 3.42 V at 5.3 V in | V_IH = 0.75 × 3.3 V = 2.48 V (`datasheet`, verify). Sim corners: 2.59 V (Qi 4.75 V, 0.25 Ω, worst diode, 350 mA burst; +0.12 V margin) to 3.55 V (USB-C 5.5 V; only 0.05 V under 3.6 V). Source impedance 7.1 kΩ limits clamp current if a charger overshoots |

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
- **Fix D3 (rev D, deferred to Tier 2 on 2026-11-03; not applicable to rev Z):** a Schottky across Q1, anode BAT, cathode SYS (third 1N5819).
  Dip becomes ≈ VBAT − 0.3 V: 3V3 min 3.01 V at 3.7 V, 2.90–2.94 V at 3.4 V. Cost: ≈ 3–4 µA reverse leakage SYS → BAT on
  external power (model Is at 25 °C; rises with temperature), irrelevant against the 50 mA termination.
  R_PD 1 kΩ → 470 Ω alone does not help (sim). Bench B2b.4 decides.
- *Steady bursts at the cutoff (applies to both tiers):* with the assumed 1 Ω LDO dropout, a 350 mA burst at VBAT 3.4 V gives
  3V3 ≈ 2.94 V. If B3 shows brownout resets (no scope: count `esp_reset_reason()` = brownout over 20 trials), raise the SYS
  cutoff to **3.5 V** (needs VBAT ≥ 3.46 V for 3V3 ≥ 3.0 V at 350 mA). The Tier 0 MVF build has BLE off, so this is a Tier 1 check.

**Other consequences:** SuperMini 5V pin sees up to 4.7 V on USB (within LDO input range, `assumed` ≤ 6 V). Battery %
cannot be read while VIN_DET = HIGH (SYS ≠ VBAT) → firmware shows "charging", reads VBAT after unplug.

### 3.2 Backfeed hazard (O14, unchanged)
Unverified whether the SuperMini has a diode between USB VBUS and its 5V pin. **Until B0.6 clears it, never connect
SuperMini USB while SYS feeds the 5V pin.** In rev Z (Tier 0) SYS is wired to the cell through the protection FETs, so a
VBUS diode would charge the cell directly from laptop USB without any charge control → **flash only with the battery
unplugged**, i.e. with the **battery switch OFF** (2026-11-30: SPST switch between the cell + and TP4056 B+, operable from
outside Part 5). Switch OFF isolates the cell; a VBUS-diode backfeed then only reaches the TP4056 BAT pin and the system.
**Charging needs the switch ON**: with it OFF and USB-C in, the TP4056 sees no cell and its output wanders (battery-absent
hiccup), so the system may brown out or the ring flicker. Switch rating ≥ 1 A DC continuous (charge current; `assumed`
requirement, check the part). The VBAT divider on SYS sits after the switch → zero drain when OFF. LDO dropout (`assumed` ≈ 0.1 V at 100 mA) → 3V3 in regulation down to SYS ≈ 3.4 V.

### 3.3 WS2812B data level — no level shifter
- V_IH = 0.7 × VDD (`datasheet`). On battery SYS ≤ 4.2 V → V_IH ≤ 2.94 V < 3.3 V. **Direct drive works on battery.**
  Tier 0 rev Z: SYS ≤ 4.2 V also while charging, so the data level always works (the ring is off while charging for the
  termination reason, §2.3). Tier 2 rev C: on external power it does not work (§2.3) → ring off while VIN_DET = HIGH.
- 330 Ω series at ring DIN; **C2 220 µF (≥ 6.3 V, 10 V preferred) + C3 100 nF** from ring VDD (+) to ring GND (−), right
  at the ring pads (2026-12-02, was 470 µF). *Why:* on a LiPo a few cm away the running sag (≈ 40 mV at 150 mA) is set by
  the battery path, not C; the bulk cap's job is to damp the LC ringing when the battery switch closes (≈ 50 nH lead +
  100 nF ceramic alone, ζ ≈ 0.18, could peak at ≈ 6.5 V, `assumed` values) and any ≥ 100 µF electrolytic does that.

### 3.4 Grounding
- Star ground at the TP4056 OUT− pad: separate returns for (a) ring and (b) SuperMini, both through hole A.
- **HX711 + load cell return via the SuperMini (decided 2026-11-26, user):** HX711 GND goes up hole B with the digital
  bundle to the S1 GND splice at the SuperMini GND pin, then home on the SuperMini return. This follows the §3.7 hole
  table and replaces the earlier "separate HX711 return to OUT−". *Why acceptable:* the HX711 draws ≈ 1.5 mA
  (`datasheet` class, verify), so the shared SuperMini return adds only microvolts of common offset; the bridge measurement is
  ratiometric to the HX711's own excitation, and its differential input rejects common ground shifts. The ring's
  current still has its own return. *Check at B9:* if the noise or zero drift tracks radio or ring activity, run a
  separate HX711 GND lead to OUT− through the battery channels in Part 5.
- AGND/DGND link via ferrite bead or 0 Ω at the star point (wire on the bench).

### 3.5 Button
Kit 12 × 12 mm tactile switch to GND on GPIO3, internal pull-up. Firmware debounce (bounce < 10 ms `assumed`, verify B7).
Short press = ring shows today's progress ≈ 3 s; long press = tare.

### 3.6 Ring power switch — **Tier 2 only** (option B, decided 2026-10-19; not built in Tier 0 rev Z, GPIO21 reserved)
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
- **Soft start (rev D, deferred to Tier 2 on 2026-11-03):** R_PU 10 kΩ → **100 kΩ**, add **10 kΩ** between the Q3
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

#### Placement and harness (CAD v4.4, decided 2026-11-23)
Positions and pocket sizes: `mechanical/v4_design_review.md` §14.2 (holes) and §14.3 (routes). Model X/Z, Y up.
- **Orientation (updated 2026-11-30):** HX711 long axis along X in its Part 5 pocket, **turned 180°** from the 2026-11-23
  layout: **analog end (E+, E−, A−, A+, B−, B+) at +X under hole C**, **digital end (GND, DT, SCK, VCC) at −X under hole B**.
  *Why:* the load-cell cable leaves the fixed block on its **+X face** (seen on the part; the drawing had assumed −X), so the
  user added **hole C Ø8 at (12.7, −26.4)**, the mirror of hole B. The leads drop straight down hole C onto the analog pads
  (shortest run for the unshielded ≈ 3.2 µV/g signal), and the HX711 digital wires go straight up hole B to the SuperMini.
- **Routing rules:**
  1. Analog (hole C, +X) and digital (hole B, −X) are on opposite ends of the module and never share an opening.
  2. In the pocket: only the button pair still uses the trough (+Z long edge) to hole B. It never runs alongside the
     A+/A− pair.
  3. The 100 nF sits directly across A+/A− at the pads (filter above); the twisted pairs stay twisted down to the pads.
- **Openings and what passes through them:**

| Opening (§14.2) | Wires |
|---|---|
| Hole A Ø6, over the TP4056 well | TP4056 OUT+, OUT−, the IN+ tap for VIN_DET, ring SYS/GND pair |
| Hole B Ø8 (−12.7, −26.4), beside the SuperMini | HX711 VCC, GND, DOUT, PD_SCK · button GPIO3 + GND (6 wires) |
| Hole C Ø8 (12.7, −26.4), mirror of B (user, 2026-11-30) | 4 load-cell leads E+, E−, A−, A+ from the cable's +X exit, straight to the HX711 analog end |
| Part 4 floor, under the load cell (2026-11-26) | IMU VCC, GND, SDA, SCL, INT straight from the GY-521 header to the SuperMini (≈ 40 mm). SDA, INT, 3V3 go to the +X pin row; SCL crosses over the module to GPIO5; IMU GND joins the SuperMini GND lead (splice S3). **Tape the wires flat to the floor**: floor top Y 16, cell underside Y 22, ≈ 5 mm clear over ≈ 1 mm wire, cell travel ≤ 0.35 mm. Cross the load-cell cable only at 90° |
| IMU hole Ø3.5 | **not used** since 2026-11-26 (may stay open; no CAD change) |
| Switch notches (tare pocket, +X wall) | button GPIO3 + GND → battery end gap → trough → HX711 pocket → hole B |
| Tie anchor 2 × Ø2.2 (−X) | no longer on the load-cell route (cable exits +X); tape the cable to the floor before hole C instead |
| LED notch D → Part 5 pocket | C2 220 µF (pocket sized for Ø6.3 × 11, `assumed`; measure the part) + C3 100 nF at the ring feed |

- **No divider tray:** the VIN_DET and SYS dividers stay in-line in the harness, heat-shrunk, near the SuperMini (§14.2).
- **Divider modules (2026-11-30):** each divider is a sealed in-line stick with 3 leads (supply, tap, GND): VIN_DET = R1–R5
  (≈ 35 mm), VBAT = R6 + R7 + C1 (≈ 15 mm). Tap lead ≤ 20 mm to the GPIO, C1 at the tap end. Check the ratio with a meter
  and run the B3 ADC calibration **before** sealing; clear heat-shrink first, epoxy only after B3 passes.
- **Why 10 k + 10 k for VBAT (2026-11-30, supersedes 3 + 3 × 10 kΩ):** only the ratio (÷ 2) matters to the firmware. The
  battery switch removed the storage-drain reason for high values; 0.2 mA while running is negligible, and 5 kΩ source
  impedance keeps pin-leakage error small (at 100 k + 100 k it would be leakage × 50 kΩ). Two parts instead of six.
- **Not verified:** the pad order on our module's silkscreen. The rule assumes the usual layout (analog pins on one short edge,
  digital on the other). Check at B0; if the layout differs, keep the rule "analog end under hole C" and re-route the digital side.
- **Cable rule 3 vs the tie anchor:** the anchor is at Z −16/−20, beside the M5 block (Z −20). It meets "≤ 10 mm from the cable
  exit" only if the cable leaves the fixed block on its side or top near the gauge end (Z ≈ −13…−20). If it leaves from the
  outer end face (≈ 20 mm further −Z, assumed from the 80 mm cell length), the anchor is too far away. The cable exit is unmeasured (B0/O2).

### 3.8 Thermal (O18) — updated for 1 A (2026-11-03)
**Assumptions:** USB-C input 4.8–5.1 V at the TP4056; system awake with the ring off, 30–110 mA; cell R_int 0.1–0.2 Ω
(`assumed`, no cell datasheet). TP4056 heat P = (V_IN − V_BAT) × I (linear charger, `datasheet` law).

**TP4056 dissipation across the charge curve (USB-C, 5.0 V):**

| Phase | V_BAT | I | P_TP4056 |
|---|---|---|---|
| Pre-charge | < 2.9 V | 0.1 A | ≈ 0.2 W |
| CC start (cell at the 3.4 V cutoff + I·R_int) | ≈ 3.55 V | 1 A | **≈ 1.45 W (peak)** |
| CC mid | 3.8 V | 1 A | ≈ 1.2 W |
| CC end / CV start | 4.2 V | 1 A | ≈ 0.8 W |
| CV tail to termination | 4.2 V | 1 A → 0.1 A | 0.8 → 0.08 W |

The IC throttles its current near ≈ 120 °C die (`datasheet`), so the real CC current at low V_BAT may be < 1 A. Log it at B2.

**Total heat inside the base while charging:**

| Source | Tier 0: USB-C at 1 A | Tier 2: Qi at 1 A (**not allowed**) | Basis |
|---|---|---|---|
| TP4056 | 0.8–1.45 W | 0.3–0.9 W (V_IN ≈ 4.3–4.5 V after D1 + RX sag) | above |
| Qi RX losses | — | 1.0–1.8 W (≈ 5.5 W out at 75–85 %) | `assumed`, no datasheet |
| D1 1N5819 (≈ 1.1 A × 0.5 V) | — | ≈ 0.55 W, **above the 1 A rating** | `datasheet` typical V_F |
| System (LDO + MCU) | 0.2–0.3 W | 0.2–0.3 W | §2.2 |
| Cell I²R (1 A) | 0.1–0.2 W | 0.1–0.2 W | assumed R_int |
| **Total** | **≈ 1.1–1.95 W** | **≈ 2.2–3.8 W** | |
| ΔT_air (h·A = 0.12–0.20 W/K) | **≈ 6–16 K** → marginal, testable | ≈ 11–32 K → R20 fails | |

For reference: the old 500 mA on Qi case was 1.3–2.0 W, so Tier 0 on USB-C at 1 A is the same thermal class as the old plan.
Charging takes ≈ 1.3 h, so the base heats for a shorter time than at 500 mA (≈ 2.5 h).

Enclosure estimate: effective outer area ≈ 0.012–0.020 m² (tumbler on top, Qi pad underneath), combined
h ≈ 10 W/m²K → **ΔT_air ≈ 6–17 K**; local hot spots on the TP4056 IC and the Qi RX PCB much higher
(the TP4056 throttles itself at ≈ 120 °C die, `datasheet`). The Qi pad also warms the floor from below.
**Verdict: no conductive thermal pad.** A conductive pad toward the load cell would carry heat *into* it (gradients
across the bridge drift the zero). What is needed is **insulation of the load cell + HX711 from the heat sources, and
venting of the heat sources**:
1. ≥ 3 mm air gap (or a PLA wall, k ≈ 0.13 W/m·K) between {TP4056 (Tier 2: + Qi RX PCB, D1/D2)} and {load cell, HX711, cell}.
2. TP4056 IC side faces air, ≥ 2 mm from any PLA; place it at the outer wall by its USB-C window with vent slots.
   Mechanical proposal (O43): 1.5 mm stand-offs + a vent next to the USB-C window — supports this rule. The TP4056 is the
   hottest part at 1 A: keep it ≥ 5 mm from the LiPo pouch (`assumed` rule — check B8).
3. No metal heat spreader within the Qi coil footprint (eddy heating, foreign-object shutdown). Keep the aluminium load
   cell outside the coil footprint (≥ 10 mm from the coil edge, `assumed` rule — check B9).
4. LiPo over the coil: only behind the coil's ferrite sheet (pouch foil heats in the field) and with ≥ 1 mm air/PLA gap.
5. Bench B8 (Tier 0: USB-C in the closed PLA base): PLA Tg ≈ 55–60 °C (`assumed`, generic) → **PLA ≤ 50 °C = R20 pass**
   (aim ≤ 45 °C). **Cell surface: stop the charge at ≥ 42 °C** (R11 / TC-P01; decision 2026-11-03). If a limit fails:
   vents, larger gap, stand-offs, then the fallback input limit (0.5 A current-limited bench supply) or an R_PROG swap by a
   skilled helper (bench plan B8.4).
6. Firmware: weighing locked while charging (R17). The COOLDOWN after unplugging must cover thermal settling: exit on
   weight stability, max 20 min (`assumed`, O43) — confirm the zero drift after a 1 A charge at B9.

---

## 4. Stage 2 bench plan
See `electronics/bench_test_plan.md`.
