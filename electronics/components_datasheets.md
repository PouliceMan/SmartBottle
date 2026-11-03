# SmartBottle — Component Parameters

**Owner:** electronics-expert · **Last updated:** 2026-10-17 (rev C)
Tags: `datasheet` · `listing` (DeviceMart page) · `assumed` (unverified — measure in Stage 2) · `measured`.
Envelopes to be measured on arrival are listed in `bench_test_plan.md` step B0.

Not in the design: 0.96" OLED, piezo buzzer, CdS LDR, 1027 ERM motor (dropped 2026-10-17), 74AHCT125 (not needed).

---

## 1. ESP32-C3 SuperMini — DeviceMart 15193215 (×2)
| Parameter | Value | Tag |
|---|---|---|
| MCU | ESP32-C3, 32-bit RISC-V, ≤ 160 MHz, Wi-Fi + BLE 5 | datasheet |
| Logic level | 3.3 V | datasheet |
| Board size | ≈ 22.5 × 18 mm; ≈ 12 mm tall with pre-soldered headers | listing / assumed |
| Onboard LDO | ME6211-class 3.3 V, 500 mA, input from 5V pin | assumed (read marking) |
| Onboard LED | Blue on GPIO8 (active LOW); red power LED always on | assumed (community pinout) |
| BOOT button | GPIO9 | assumed (community pinout) |
| Deep sleep (chip) | ≈ 5 µA | datasheet |
| Radio TX peak | ≈ 335 mA (Wi-Fi); BLE lower | datasheet (verify table) |
| USB | Native USB-Serial-JTAG on GPIO18/19 | datasheet |
| VBUS → 5V pin diode | **unknown** | measure (B0) |

## 2. Load cell VLT-LCS002 — DeviceMart 15961057
| Parameter | Value | Tag |
|---|---|---|
| Capacity | 1 kg | listing |
| Size / fixings | 80 × 12.7 × 12.7 mm, fixed end M5, live end M4 | listing (see PROJECT_STATE §2.2) |
| Output | ≈ 1.0 mV/V | listing / assumed |
| Bridge resistance | ≈ 1 kΩ | assumed (typical for this class) — measure E+/E− |
| Wire colours | Red E+, Black E−, White A−, Green A+ (common convention) | assumed — verify by resistance |

## 3. HX711 module — DeviceMart 1327440 (SZH-SSBH-016)
| Parameter | Value | Tag |
|---|---|---|
| Size | 35 × 22 mm (PROJECT_STATE) | listing / assumed — measure incl. header height |
| ADC | 24-bit ΣΔ, ch A gain 128/64 | datasheet |
| Data rate | 10 Hz (RATE pin LOW, module default) or 80 Hz | datasheet / assumed (module default) |
| Supply | 2.6–5.5 V; run at 3.3 V | datasheet |
| Supply current | ≈ 1.5 mA normal; < 1 µA power-down (PD_SCK HIGH > 60 µs) | datasheet |
| Input noise | ≈ 50 nV rms at gain 128, 10 Hz | datasheet |

## 4. MPU-6050 GY-521 — DeviceMart 1247052
| Parameter | Value | Tag |
|---|---|---|
| Size | ≈ 21 × 16 mm | assumed — measure |
| Interface | I²C 0x68 (AD0 LOW), ≤ 400 kHz | datasheet |
| Supply | GY-521 onboard regulator, 3.3–5 V in | listing / assumed |
| Current | ≈ 3.9 mA accel + gyro; tens of µA low-power accel | datasheet |
| INT | push-pull, active HIGH default | datasheet |
| I²C pull-ups | 4.7 kΩ on module | assumed |

## 5. WS2812B 24-LED ring — DeviceMart 1326932 (SZH-LD088)
| Parameter | Value | Tag |
|---|---|---|
| Size | OD 86, ID 71 mm (PROJECT_STATE) | listing |
| VDD | 3.5–5.3 V | datasheet |
| V_IH | 0.7 × VDD | datasheet |
| Current, full white | ≈ 60 mA/pixel → 1.44 A ring | rule of thumb — never allowed (cap 150 mA) |
| Quiescent, all off | ≈ 0.5–1 mA/pixel | assumed — **measure** |
| Protocol | 800 kHz single-wire NRZ, GRB order | datasheet |

## 6. Power
### 6.1 Qi 5 V 1 A set (TX + RX) — DeviceMart 12242275
| Parameter | Value | Tag |
|---|---|---|
| RX coil | ≈ Ø40 mm | listing — measure (also thickness) |
| RX PCB size | unknown | measure (open issue O1) |
| Output | 5 V, ≤ 1 A | listing |
| TX supply | 5 V (presumed) | assumed — read TX board marking |

### 6.2 TP4056 USB-C module — DeviceMart 14480641 (×2)
| Parameter | Value | Tag |
|---|---|---|
| Size | 27.5 × 16.5 mm | listing / assumed |
| Input | 4.0–8 V | datasheet |
| Charge current | I = 1200 V / R_PROG; default 1.2 kΩ → 1 A | datasheet / listing |
| **Chosen** | **R_PROG 2.4 kΩ → 500 mA** (decided 2026-10-17); kit fallback 1 k + 1 k + 330 Ω = 2.33 kΩ → 515 mA | design |
| Pinout (SOP-8) | 1 TEMP · 2 PROG · 3 GND · 4 VCC · 5 BAT · 6 STDBY · 7 CHRG · 8 CE | datasheet |
| R_PROG location | SMD resistor from IC pin 2 to GND, often silkscreen R3, marking "122" | assumed (common module layout) — verify B2.1 |
| Thermal regulation | Charge current reduced near ≈ 120 °C die | datasheet |
| IN− / OUT− / B− | IN− = OUT− (system ground); B− isolated by FS8205A | assumed — verify by continuity (B0.4) |
| Termination | 4.2 V CV; ends at I_PROG/10 | datasheet |
| Protection | DW01A + FS8205A, pads B± / OUT± | listing says "protection" — verify variant (B0) |

### 6.3 Battery TW102050 — DeviceMart 1376863
| Parameter | Value | Tag |
|---|---|---|
| Capacity / chemistry | 1000 mAh LiPo, 3.7 V nom., 4.2 V full | listing |
| Envelope | 50 × 20 × 10 mm | listing |
| Protection | Integrated PCM | listing |
| Max charge rate | unknown → 0.5 C used | assumed |
| Connector / polarity | unknown | measure (B0) — **check polarity before plugging into TP4056** |

## 7. Lab-kit parts used
| Part | Use | Tag |
|---|---|---|
| 12 × 12 mm tactile switch + cap | Button (GPIO3) | lab kit inventory |
| Resistors 330 Ω / 1 kΩ / 10 kΩ | DIN series (330); power-path R_PD (1 k); VIN_DET divider (1 k + 3 × 10 k); bench SYS divider (2 × 10 k); R_PROG fallback (2 × 1 k + 330) | lab kit inventory |
| MB-102 breadboards, jumpers | Stage 2 bench | lab kit inventory |
| 1602 I²C LCD | Optional bench debug display only (not in product) | lab kit inventory |

## 8. Parts assumed from lab bins (NOT in order, NOT in kit) — confirm availability
| Part | Use | Needed for Stage 2? |
|---|---|---|
| 470 µF ≥ 6.3 V electrolytic + 100 nF | SYS buffer at ring feed | Yes |
| 10 µF + 100 nF | HX711 VCC decoupling | Recommended |
| 100 nF (C0G/film preferred) | HX711 A+/A− differential input filter | Recommended (B4) |
| 100 kΩ × 2 + 100 nF | Final SYS divider | No (bench uses 10 kΩ) |
| 2.4 kΩ 0805/0603 SMD | TP4056 R_PROG swap | Yes — or kit fallback 1 k + 1 k + 330 Ω |
| 1N5819 Schottky × 2 | D1 Qi/USB OR-ing, D2 power-path load diode | **Yes (D2, B2b)** |
| P-MOSFET AO3401A-class (SOT-23) × 1–2 | Q1 power path; Q2 ring switch (option B/C) | **Yes (Q1, B2b)** — order if the bin has none |
| N-MOSFET 2N7002-class | Q3 ring-switch level shift | Only if ring switch chosen |
| SOT-23 → DIP adapter | Breadboarding Q1/Q2/Q3 | Yes (or dead-bug solder) |
| Ferrite bead / 0 Ω | AGND–DGND link | No (wire) |

P-FET selection rule (any equivalent is fine): P-channel, V_DS ≤ −20 V, I_D ≥ 2 A, V_GS(th) between −0.5 and −1.3 V,
R_DS(on) ≤ 0.1 Ω at V_GS = −2.5 V. Values above are class values (`datasheet`-type) — check the part actually bought.
