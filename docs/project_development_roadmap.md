# SmartBottle — Development Roadmap (4 weeks to Tier 0)

**Owner:** systems-expert · **Status as of:** 2026-11-03 (Tuesday) · Milestones, tiers and decisions:
`docs/PROJECT_STATE.md` §1 and §2.5 (wins on conflict). Test cases: `docs/verification_matrix.md`.

**Goal:** the **Tier 0 prototype is complete by Tuesday 2026-12-01**. Tier 1 and Tier 2 are done only if time is
left. The **course final demo / report date is not known yet** (user to supply); when it is, add it here and to
PROJECT_STATE §1, and decide how much Tier 1 fits between 12-01 and that date.

**Tier 0 (MVP)** = v4.3E base assembled with the real tumbler; battery powered, USB-C charging at the stock 1 A;
"rev Z" power (no purchases); HX711 weighing, long press = tare, short press = progress on the ring; drink/refill
events in the serial log; firmware `SMARTBOTTLE_MVF` build (BLE and sleep off, IMU optional).
**Tier 0 tests:** TC-I01, TC-M01, TC-M06, TC-S01, TC-P01 (USB-C), TC-P02, TC-U01 (a–c).

**Rules that keep surprises low:** no further purchases for Tier 0; no SMD rework; every charge supervised
(stop at ≥ 42 °C, R11); CAD is not frozen, but each print must answer one question (fit, lock, wiring) so
iterations stay short; record every result the same day (O45 shows what happens otherwise).

## 1. Week plan

| Week | Bench / electronics | Print / CAD | Firmware | Tests / docs | Milestone (end of week) |
|---|---|---|---|---|---|
| **W1** 11-03 → 11-09 | Finish B0 (load-cell threads for M4/M5, HX711 height C11, B0.6 USB/5 V diode, O14); B1, B7, B5, B4, B6 on USB; first **supervised 1 A charge** in open air | Record the 10-28 print results (O45: gauge rings, gaps, sleeve fit); rebuild the sleeve to the real tumbler OD; **lock iteration 1** (print sleeve only, ≈49 min) | Bench sketches run on hardware; MVF build flashes and reads the HX711 | TC-P02; TC-P01 run 1 (open air); first load-cell calibration with weighed water | Every module works alone on the breadboard; cell charged safely once |
| **W2** 11-10 → 11-16 | Rev Z on the breadboard from the battery (B3 rev Z): SYS = TP4056 OUT, VIN_DET divider from kit resistors; build the wiring harness on a printed Part 5 (O44) | **Next CAD round:** 12 × 12 tare-switch pocket (O37), wiring fit / Part 5 height decision (O44), cable clip (O16), IMU axis (O29), stand-offs + vent next to USB-C (O43); **lock iteration 2** | MVF: tare on long press, progress on short press, drink/refill events in the serial log, weighing locked while VIN_DET HIGH | TC-U01 (a–c) and TC-S01 on the breadboard rig | MVF complete on battery (breadboard) |
| **W3** 11-17 → 11-23 | Move the harness into the printed base; check the load-cell cable route (no wire across the weighing junction) | Print the CAD-round parts (Part 4, Part 5, cup, sleeve, diffuser as needed); assemble with M4/M5; check the one-M5 stiffness (O4) | MVF on the assembled unit; calibration constants stored | TC-I01, TC-M01, TC-M06; TC-S01 on the assembly | **Assembled unit weighs on battery** |
| **W4** 11-24 → 12-01 | Closed-base charge on USB-C with thermocouples | Buffer: one reprint slot for whatever failed in W3 (no new features) | Bug fixes only; set the cool-down length from the measured zero recovery | TC-P01 run 2 (closed base, PLA ≤ 50 °C, zero-recovery time); repeat any failed Tier 0 test; log all results in the matrix | **12-01: Tier 0 complete**, all seven Tier 0 tests recorded |

Report and presentation run in parallel from W2: a slide or section per week (photos, test results, decisions),
so the final report is mostly assembly work. Owner split is a team decision (`team/shared/`).

## 2. If time (after Tier 0)

| Tier | Work | Tests |
|---|---|---|
| **1** | IMU rest gating tuned; BLE events in nRF Connect (no custom app); light sleep; daily total in NVS; goal + time over BLE | TC-S02, TC-K01, TC-E01, TC-U01 (d), TC-P03 (USB-C), TC-P04 (≥ 1 day), TC-U02, TC-M07, TC-M05 (drop last/optional), TC-M08 (simplified) |
| **2** (stretch) | Qi charging (O1 pocket, O18 layout); rev C power path + ring switch for ≈8 days (FETs/diodes, SOT-23 adapters, ≤ ₩4,400 estimate, BOM §2.1); rev D soft start (O42); custom app | TC-P01 Qi run, TC-P03 Qi runs, TC-P04 8-day target |

## 3. Decisions applied

| Date | Decision | Effect on the plan |
|---|---|---|
| 10-17 | R5 intake accuracy = ±5 mL | TC-S02 pass criterion (Tier 1); error budget ±2.09 mL worst case |
| 10-17 | ERM and LDR dropped; button short = progress, long = tare | R15 → TC-U01 |
| 10-26 | All printed parts PLA | R20 (PLA ≤ 50 °C) → TC-P01, TC-M08 |
| 10-28 | Concept E (cup + crush-rib sleeve) | TC-M07 tests the real tumbler in its sleeve; collet only a fallback |
| **11-03** | **1 A charging (stock R_PROG), USB-C only** | R11/R14/R20 at 1 A; TC-P02 ≤ 1.1 A; TC-P01 stop rule + zero-recovery log; 2.4 kΩ dropped from the BOM |
| **11-03** | **Tiers, Tier 0 by 12-01; rev Z zero purchase; no custom app; M4/M5 in hand; kit 12 × 12 switch; CAD not frozen** | This 4-week plan; R18 → measure/report ≥ 1 day; Qi parts of R11/R17/R20 → Tier 2; Tier 2 parts optional |

## 4. Risks to the 12-01 date

| Risk | Early sign | Response |
|---|---|---|
| Electronics do not fit the Ø86 × 14 mm base (O44) | W2 harness on printed Part 5 does not close | Grow Part 5 (one parameter) or an open electronics bay; decide in the W2 CAD round |
| Sleeve lock needs more iterations | Lock iteration 2 still fails | Freeze the best lock at the end of W2; improve later as Tier 1 |
| Cell or PLA too hot at 1 A | TC-P01 run 1 or 2 trips the 42 °C / 50 °C limit | Limit the input to 0.5 A (bench supply) or swap R_PROG to 2.4 kΩ (PROJECT_STATE fallback) |
| Printer slots | Booking not available in W3 | Book W3 and W4 slots in W1 (O20) |
| Results not recorded | A test is run but not in the matrix | Record the same day; the live checklist link is in PROJECT_STATE §1 |
