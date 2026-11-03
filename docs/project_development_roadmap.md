# SmartBottle — Development Roadmap

**Owner:** systems-expert · **Status as of:** 2026-10-26 (Monday) · Milestones and decisions:
`docs/PROJECT_STATE.md` (wins on conflict). Verification cases: `docs/verification_matrix.md`.

**Now: Stage 2 day 1.** DeviceMart parts arrived 2026-10-26; nothing is printed or measured yet.
**Every printed part is PLA** (user decision 2026-10-26: no ASA, no TPU).

## 1. Stage overview

| Stage | Scope | Status | Blocker / next gate |
|---|---|---|---|
| 1 | Requirements, architecture, sourcing | **Done** except small parts | Lab-bin check / buy: FETs, 1N5819, SOT-23 adapters, 2.4 kΩ, 100 kΩ (O38); M4/M5 screws under review (M3-only study) |
| 2 | Breadboard bench test + load-cell calibration | **Started 2026-10-26** | B0 incoming inspection; power path B2b blocked on the FETs (O38) |
| 3 | CAD (SolidWorks via Python) | **v4.3E concept E built 2026-10-28** (v4.2 fallback) | Sleeve rebuild to the real tumbler OD after the gauge-ring test; O1 Qi RX pocket and O18 thermal layout need measured parts |
| 4 | Printing + mechanical assembly | **Not started** | PLA test prints (insert coupon, groove coupon), then PLA cradle + collar on H2S No.11–13 |
| 5 | System verification, report, final presentation | **Planning done** (R1–R20, math, test matrix) | Stages 2 and 4 |

Rough completion (judgement, not measured): Stage 1 ≈ 95 %, Stage 3 ≈ 80 %, Stage 5 ≈ 25 %, Stages 2 and 4 ≈ 0 %.

## 2. Decisions applied

| Date | Decision | Effect on the plan |
|---|---|---|
| 10-17 | R5 intake accuracy = ±5 mL | TC-S02 pass criterion; error budget (±2.09 mL worst case) leaves ×2.4 margin |
| 10-17 | ERM motor and LDR dropped; button short = progress, long = tare | Feedback = LED ring + app; R15 → TC-U01 |
| 10-17 | Charge current 500 mA (R_PROG 2.4 kΩ); idle = light sleep | TC-P02 + TC-P01; TC-U01 (d) |
| 10-17 | Lab printers, lab filament | Filament is not planned spend; reserve ₩210,084 (estimate) |
| 10-19 | Runtime ≈8 days (RING_EN), pre-charge baseline, goal 2000 mL, BLE windows | R17–R19 → TC-P03, TC-P04, TC-U02 |
| **10-26** | **All printed parts PLA** | Cradle + collar move to the PLA machines under the PLA-fallback conditions (`mechanical/custom_parts_dfm.md`); TPU parts 1C, 1D, 5F get PLA replacements (pending mechanical proposal); ASA groove coupon and TPU test plate dropped; new R20 (PLA ≤ 50 °C) → TC-P01, TC-M08; PLA notes on TC-M05, TC-M07, TC-K01 |

## 3. Stage detail

### Stage 1 — Requirements, architecture, sourcing
- [x] Concept, MCU, light ring, power set; DeviceMart order ₩83,916 **received 2026-10-26**.
- [x] OLED dropped (bench aid), buzzer removed, ERM and LDR dropped.
- [ ] Lab bins first, then buy (O38): P-FET AO3401A-class ×2, 2N7002 ×1, 1N5819 ×2, SOT-23 adapters ×3,
      2.4 kΩ ×2, 100 kΩ ×2 (≤ ₩4,500 if all bought, estimate; BOM §2.1).
- [ ] M4×10 ×2, M5×10 ×1 (≈₩6,000 incl. shipping, estimate): confirm threads at B0.9; under review by the
      M3-only study (`mechanical/proposals/m3_only_fixings.md`).
- [ ] Confirm lab PLA supply and booking rules (O20); tare switch 6 × 6 tall plunger or pocket change (O37).

### Stage 2 — Bench test and calibration (from 10-26)
- [ ] B0 incoming inspection: measure the HX711 module height (C11/O2), Qi RX PCB (O1), load-cell threads (B0.9).
- [ ] Safety first: bench step B0.6 (USB/5 V diode) before USB and battery are ever connected together (O14).
- [ ] Breadboard per pin map rev B (`interfaces.md` §2); bench steps B1/B7/B5/B4/B6 on USB.
- [ ] Swap R_PROG to 2.4 kΩ; TC-P02, then TC-P01 on USB-C (log PLA-adjacent temperatures later in the closed base).
- [ ] Calibrate scale factor and offset with weighed water (10–500 g); first runs of TC-S01, TC-E01, TC-U01.
- [ ] After the FETs arrive: B2b power path, B3 battery MCU, ring switch, main sketch on battery.

### Stage 3 — CAD
- [x] v4.2 (2026-10-19): 0 interferences; gaps 0.350 / 0.400 / 1.000 / 1.000; M4 counterbores and O31 fixed.
- [x] v4.3E concept E (2026-10-28, `build_smartbottle_v4_3E.py`): rigid cup + crush-rib sleeve replace 1B/1C/1D; 0 interferences, same gaps.
- [ ] PLA replacements for grip ring 1C, floor tray 1D, foot ring 5F (mechanical proposal, pending).
- [ ] Next round: O18 thermal layout (≥ 3 mm gaps, TP4056 at the wall with vents, HX711 pocket 5 mm), O1 Qi RX
      pocket, O16 cable clip, O29 IMU axis.

### Stage 4 — Fabrication and assembly (lab PLA printers X1C No.03–10, H2S No.11–13)
- [ ] PLA insert coupon (O5) and PLA groove coupon (T2-PLA finger flex test).
- [ ] PLA cradle + collar (4 h 40 min / 86 g sliced) if T2-PLA passes; Parts 4, 5, 2 in PLA.
- [ ] PLA 1C/1D/5F once mechanical has the replacement design.
- [ ] Assemble; check one-M5 stiffness (O4) and the 0.9 mm skirt clearance (O9); TC-I01, TC-M01, TC-M06, TC-M07.

### Stage 5 — Verification, report, presentation
- [x] Requirements R1–R20 with linked test cases; measurement model and error budget vs R5 = ±5 mL.
- [x] Progress presentation Mon 2026-10-19 (teacher feedback not recorded yet).
- [ ] Run TC-S01, TC-S02, TC-K01, TC-E01, TC-M05, TC-M08, TC-P01 (closed base, Qi), TC-P03, TC-P04, TC-U01, TC-U02.
- [ ] Final report and demo.

## 4. Next two weeks (proposed)

| When | Action | Owner |
|---|---|---|
| **Mon 10-26** | B0 inspection; bench B1/B7/B5/B4/B6 on USB; PLA test coupons | electronics, mechanical |
| 10-26 → 10-28 | Lab-bin check for O38 parts; buy what is missing (+ screws if the M3 study keeps them) | systems + user |
| 10-26 → 10-28 | PLA replacement proposal for 1C/1D/5F; T2-PLA flex test | mechanical |
| 10-27 → 10-30 | PLA cradle + collar print; calibration; TC-S01, TC-E01, TC-P02, TC-U01 on the bench | mechanical, electronics, firmware |
| After the FETs | B2b, B3, ring switch, battery runs; TC-P01 (Qi, closed base), TC-P04 | electronics, firmware, systems |
| 11-02 → 11-06 | Assembly; TC-M01, TC-M06, TC-M07, TC-M08 | mechanical, systems |
