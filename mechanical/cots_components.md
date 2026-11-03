# COTS Components — CAD Envelopes (v4.0)

COTS parts are modelled as simple envelope boxes/cylinders (`cad_models/cots/`), sized from the DeviceMart
listings. Status: `confirmed` = measured · `assumed` = listing value, not measured · `open` = unknown.
**Nothing here has been measured yet.** The DeviceMart order arrived 2026-10-26 (B0 incoming inspection pending). Interface contract: `docs/interfaces.md` §1.
DeviceMart numbers are carried over from the earlier catalog; check them against the order.

| ID | Component (DeviceMart no.) | Envelope in CAD (mm) | Location in CAD | CAD model | Status |
|---|---|---|---|---|---|
| S01 | Load cell VLT-LCS002 1 kg (15961057) | 80 × 12.7 × 12.7; M5 pair at fixed end, M4 pair at live end, 15 pitch per pair, inner holes 40 apart; double-hole flexure (2 × Ø9, 7 apart); holes assumed **through** (decides the M3-only option) | Y 22–34.7, through Part 4 wall | `COTS_LoadCell_VLT-LCS002` | assumed |
| S01-ADC | HX711 module (1327440) | 35 × 22 × 4 | Part 5 pocket 36 × 23 × 4, −Z side | `COTS_HX711_35x22` | assumed |
| S02 | MPU-6050 GY-521 (1247052) | ~21 × 16 × 3 | Part 4 boss, 2 × Ø2 pins at 15 pitch | `COTS_MPU6050_GY521_Box` | assumed |
| E01 | ESP32-C3 SuperMini (15193215) | ~22.5 × 18, ~12 tall with soldered headers | Part 4 pocket 18.5 × 23 × 1 | `COTS_ESP32_C3_SuperMini` | assumed |
| A01 | WS2812B 24-LED ring (1326932) | OD 86, **ID 71**, 2.8 | On Part 5, under Part 2; Part 4 spigot Ø70 | `COTS_WS2812B_Ring_86x72` (file name is old; geometry per listing) | assumed (listing) |
| A02 | 1027 coin ERM | Ø10 × 2.7 | **Dropped 2026-10-17** — pocket removed in v4.1 | `COTS_ERM_1027` (unused) | dropped |
| P01 | Qi 5 V 1 A RX/TX set (12242275) | RX coil ≈Ø40 × 1.2; **RX PCB unknown** | Coil in Part 5 underside recess Ø49 × 1.5; PCB pocket missing (O1) | `COTS_Qi_Receiver_Coil` | open |
| P02 | TP4056 USB-C (14480641) | 27.5 × 16.5 | Part 5 pocket 18.5 × 28.5 × 6.2, USB-C window +Z | `COTS_TP4056_Module` | assumed |
| P03 | LiPo TW102050 1000 mAh (1376863) | 50 × 20 × 10 (+ PCM) | Part 5 pocket 56 × 22 × 10.5, centred | `COTS_LiPo_TW102050` | assumed (listing) |
| B01 | Tactile tare button | Ø7.2 port | Part 5 +X port, switch pocket 8 × 8 × 12 | — | assumed |
| M01 | Tumbler | Ø70–73 at the grip zone (≈27 mm above its base); PLA cradle needs OD ≳ 72 with contact ID 74 (H1, §12) | On the floor tray (Y 43), gripped by the groove element (TPU ring dropped 2026-10-26) | `COTS_Tumbler_500mL` (not in v4 assembly) | assumed |

## Fasteners and hardware

| Item | Qty | Use | Status |
|---|---|---|---|
| M5 × 10 SHCS | 1 | load-cell fixed end, from below (max ≈18 long) | **to buy** (not in the order, O38) |
| M4 × 10 SHCS | 2 | cradle → live end, from the tumbler floor (max ≈15 long) | **to buy** (not in the order, O38) |
| M3 kit (16034645): stainless SHCS M3, 12 lengths 4–30, + M3 nuts | 1 kit | M3 × 16 ×4 Part 5 → Part 4; M3-only load-cell option (`proposals/m3_only_fixings.md`) | **arrived 2026-10-26**; lengths, nut size and washers (none listed) not checked. SHCS only, so no low-head screws |
| M3 washers ISO 7089 (Ø7) ×2, ISO 7093 (Ø9) ×1 | — | only for the M3-only load-cell option | **to buy if that option is chosen** (unless the kit has them) |
| AMTEC Spredsert M3 × 5 press-in insert (1067969) | 10 (4 used) | Part 4 bosses, Ø4.2 × 6 pilot | **arrived 2026-10-26**; OD/length not measured; hole size to verify (O5) |
| Non-slip foot | 1 | Part 5 underside groove R38–40.5 × 1.2 | TPU foot ring (5F) **dropped 2026-10-26 (all-PLA)**. Proposal: COTS NBR O-ring CS 2.0, ID ≈ 74–75 in the groove, or self-adhesive rubber feet (`v4_design_review.md` §12.2) — **to buy if approved** |
| Grip element in the finger-tip groove | 1 | replaces the TPU grip ring 1C | **Proposal:** COTS NBR-70 O-ring, CS 1.5 / 2.0 / 2.5 chosen from the tumbler OD, ID ≈ 72.5–75 (§12.2) — **to buy if approved** |
| 3M diffuser film strip (optional) | 1 | Part 2 outer face | optional |

## Dropped / not used in v4

OLED 0.96" (1311755) — dropped 2026-10-12. Piezo buzzer — not allowed. LDR — dropped 2026-10-17 (never in v4/v4.1 CAD).
Old COTS models not used by the v4 assembly: `COTS_LoadCell_1kg`, `COTS_StrainGage_LoadCell`,
`COTS_LiPo_1000mAh`, `COTS_WS2812B_LED_Ring`, `COTS_MPU6050_IMU`, `COTS_TP4056_Module_Real`,
`COTS_M3*`, `COTS_Tactile_Button` (+ their STEP sources).
