# SmartBottle — Interface Contracts

Values here are **contracts between domains**: one expert depends on another expert's value.
Change a row only through the orchestrator. The `Owner` column names the expert who sets the value; the `Consumer` column names the experts who must be told when it changes.
Status: `confirmed` (measured or decided) · `assumed` (from a datasheet or listing, not yet measured) · `open`.

---

## 1. Mechanical ↔ Electronics: component envelopes & mounting

| Component | Envelope (mm) | Mount / location in CAD | Status | Owner | Consumer |
|---|---|---|---|---|---|
| ESP32-C3 SuperMini | ~22.5 × 18 × ~12 (with headers) | Part 4 pocket | assumed | electronics | mechanical |
| HX711 module | 35 × 22 × ≤4 incl. wiring? | Part 5 pocket 36×23×4, −Z side, ≤50 mm from load-cell fixed end, away from Qi coil | assumed / proposed | electronics | mechanical |
| MPU-6050 GY-521 | ~21 × 16 | Part 4 IMU boss with pins | assumed | electronics | mechanical |
| WS2812B 24 ring | OD 86, ID 71 | On Part 5, under Part 2 diffuser | confirmed (listing) | electronics | mechanical |
| TP4056 USB-C | 27.5 × 16.5 | Part 5 pocket, radial USB-C window | assumed | electronics | mechanical |
| TW102050 LiPo | 50 × 20 × 10 | Part 5, centred | confirmed (listing) | electronics | mechanical |
| Qi RX coil + PCB | coil ≈Ø40; PCB unknown | Part 5 floor; PCB pocket open (O1) | open | electronics | mechanical |
| Tare button | Ø7.2 port; switch must fit 8 × 8 × ≤11.2 mm | Part 5 radial port + switch pocket (v4.1) | assumed — measure the switch | electronics | mechanical |
| Load cell VLT-LCS002 | 80 × 12.7 × 12.7, M5 fixed / M4 live | Part 4 wall window + U-notch | confirmed (listing) | mechanical | electronics |

**Wiring rule:** no wires cross the weighing junction (Part 1 is fully passive). The only electrical part on the
floating side is the load cell's live end; its 4 wires leave from the fixed end.

## 2. Electronics ↔ Firmware: pin map

Owner: electronics. Consumer: firmware. **Source of truth: `electronics/schematics.md` §1**; this table must mirror it.

Rev C (electronics, 2026-10-17). Implemented in firmware 2026-10-19, including GPIO20 VIN_DET and GPIO21 RING_EN (compiled; not yet run on hardware).

| GPIO | Function | Status |
|---|---|---|
| 0 | MPU-6050 INT (motion wake) | design |
| 1 | Battery divider on SYS (ADC); valid only when VIN_DET is LOW. **Tier 0 (rev Z):** kit divider 10 k + 10 kΩ (2026-11-30), SYS = VBAT | design |
| 3 | Tare button (active LOW) | design |
| 4 / 5 | I²C SDA / SCL (MPU-6050 0x68 only) | design |
| 6 | WS2812B DIN via 330 Ω, **no level shifter**: the ring runs from VBAT 3.0–4.2 V, so 3.3 V logic meets V_IH | design |
| 7 / 10 | HX711 DOUT / PD_SCK (keep PD_SCK HIGH while sleeping → HX711 powered down) | design |
| 2, 8, 9 | Strapping pins — leave unconnected (8 = onboard LED, 9 = BOOT) | confirmed (C3 datasheet) |
| 18 / 19 | USB D−/D+ — not used | confirmed |
| 20 | VIN_DET (HIGH = Qi/USB present; 1 k+10 k / 2×10 k divider from TP4056 IN+) | design |
| 21 | **Tier 0: unconnected, reserved.** Tier 2: RING_EN (only if the ring switch is fitted; drive DIN LOW before switching the ring off) | design |
| — | ERM, LDR, buzzer, OLED: **removed** (decided 2026-10-17) | — |

## 3. Power budget (electronics → systems)

Full budget: `electronics/schematics.md` §2. Contract values:

| Item | Value | Status |
|---|---|---|
| WS2812B ring cap | **≤150 mA total** (≈ brightness 64/255); off while VIN_DET is HIGH and below 3.5 V | design |
| Ring quiescent (all LEDs off) | ~12–24 mA → without a ring switch (Tier 0) the battery lasts ≈1–3 days; with one (Tier 2), ≈8 days (`schematics.md` §2.6) | assumed — measure at bench step B6 |
| Low-battery shutdown | 3.4 V on SYS under load (Tier 0: includes the cell protection FETs' drop; Tier 2: the power path's ≤50 mV drop) | design |
| Charge current | **1 A, stock R_PROG 1.2 kΩ** (decided 2026-11-03); termination ≈100 mA; ≈1.3 h full charge; **USB-C only** (charger ≥ 2 A; Qi charging is Tier 2) | decided |
| TP4056 dissipation | 0.8–1.45 W on USB-C (peak at the start of constant current) | estimate — measure at B8 |
| Power path | **Tier 0 "rev Z":** none. SYS = TP4056 OUT = VBAT (≤ 4.2 V); system load ≤ 50 mA while charging so the charger terminates. Rev C P-FET + 1N5819 load sharing is Tier 2 | decided 2026-11-03 |
| Ring switch | **Tier 0:** none; ring always powered from SYS, firmware sends all-off; GPIO21 left unconnected (reserved for Tier 2) | decided 2026-11-03 |
| **SAFETY:** never connect SuperMini USB and the battery at the same time until the USB/5 V diode is verified (bench step B0.6) | — | open |

## 4. Mechanical ↔ Firmware: physical constants used in code

| Constant | Value | Source | Status |
|---|---|---|---|
| Load-cell capacity | 1 kg | listing | confirmed |
| Overload stop gap | 0.35 mm | CAD v4 | confirmed (design) |
| Tumbler + full water | ~250 g + ≤500 g | spec | assumed |
| IMU mounting orientation (axes vs. base) | open | CAD Part 4 | open |

## 5. Firmware ↔ App: BLE (firmware, 2026-10-19)

Full byte formats and radio-on windows: `firmware/ble_protocol.md`. All values are little-endian.

| Characteristic | UUID | Access | Format |
|---|---|---|---|
| Service | `96b20001-8bd5-4438-9a3d-ed0b961c7ccd` | — | — |
| Today's intake | `96b20002-…` | read / notify | uint16, mL |
| Daily goal | `96b20003-…` | read / write | uint16, mL (250–6000 accepted, stored in NVS) |
| Time | `96b20004-…` | read / write | uint32 UTC epoch + optional int16 time-zone offset in minutes |

The radio is **not** always on (policy approved 2026-10-19, O34): it is on while charging plus 120 s after unplugging, for 120 s after boot or a short button press, and while an app is connected (up to 5 min on battery).
