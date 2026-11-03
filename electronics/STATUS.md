# Electronics — STATUS

**Updated:** 2026-10-28 · Owner: electronics-expert

## Current state
- **DeviceMart parts arrived 2026-10-26; nothing measured yet.** Next: **B0 incoming inspection**, then the Day 1 steps
  (`bench_test_plan.md`): B1, B2 (kit R_PROG), B4, B5, B6.1–3, B7, B8.1. Blocked on O38 parts: B2b, B3, B6.4, B8.2–3, B9.
- Pin map **rev C** in `schematics.md` §1 (source of truth, unchanged): GPIO0 IMU INT · 1 SYS ADC · 3 button · 4/5 I²C ·
  6 WS2812B DIN · 7 HX711 DOUT · 10 HX711 PD_SCK · **20 VIN_DET** · **21 RING_EN**. GPIO2/8/9 and 18/19 carry nothing external.
- **SPICE sim set `electronics/sim/` (2026-10-28):** `power_path.cir`, `ring_switch.cir` (ngspice, `.control` + `wrdata`),
  `models.lib`, `run_checks.py` (Python hand check, runs), `README.md`. ngspice is **not installed** (download needs user
  OK). The decks were cross-checked in the locally installed **QSPICE** (converted copy) and with `run_checks.py`. The two agree within ≈ 40 mV.
- **Sim findings (all device values assumed):**
  1. Slow loss of Qi → SYS on the Q1 body diode ≈ VB − 0.6 V for 5–8 ms → 3V3 2.80 V (VB 3.4) / 2.90 V (VB 3.7). Fix
     candidate **D3** Schottky across Q1 (BAT→SYS): 3.01 V at 3.7 V. Fast USB unplug is fine (≤ 0.1 V dip).
  2. A 350 mA burst at VB 3.4 V → 3V3 ≈ 2.94 V (assumed 1 Ω LDO dropout) → cutoff may need 3.5 V (B3 decides).
  3. The rev C ring hard switch gives a 9–21 A / ≈ 2 µs inrush and a 0.5–1.0 V SYS spike. Fix candidate **soft start**: R_PU 100 k,
     10 k gate series, 4.7 nF gate–drain → 0.3–0.5 A, droop ≤ 63 mV, V_GS(on) −2.71 V at SYS 3.0 V.
  4. Passes: no reverse current into BAT (≤ 1 µA) · Q1 off on external power · VIN_DET 2.59–3.55 V (only 52 mV under the 3.6 V
     limit at 5.5 V USB-C) · GPIO1 ≤ 2.1 V on battery · Q2 fully on at SYS 3.0 V, 9–14 mV drop at 150 mA.
  5. Full white on external power would overload D2 (1.8 A) and the Qi RX (2.3 A), so "ring off while VIN_DET HIGH" is safety-relevant.
- O12 option B (ring switch, GPIO21) decided; not built (no FETs). Charging 500 mA (R_PROG 2.4 kΩ; kit fallback 2.33 kΩ).
- O13 power path on paper (`schematics.md` §3.1), verify at B2b. O16 HX711 filter + cable rules §3.7. O18 thermal §3.8
  (cell ≤ 42 °C pass, ≥ 45 °C abort; PLA contact ≤ 45 °C).
- Bench SYS divider = 2 × 10 kΩ (≈ 190 µA → disconnect it for sleep-current runs). All numbers are `assumed`/`datasheet` until measured.

## Open tasks
- [ ] **Decision (user):** fit D3 and/or the ring soft start (rev D candidates). This adds 1 × 1N5819, 1 × 4.7 nF, 1 × 100 kΩ
      (+ 10 kΩ from the kit) to O38
- [ ] Run `ngspice -b` on both decks once ngspice is installed. Confirm the syntax and that the results match the QSPICE numbers
- [ ] **B0** incoming inspection: envelopes → mechanical; TP4056 IN−/OUT− continuity; **B0.6 SuperMini VBUS→5V diode** (O14)
- [ ] B2 R_PROG swap; B2.4 full-charge temperature log · B4 HX711 noise/linearity · B5 IMU axis (O29)
- [ ] B6.1–3 ring capped + all-off current · obtain O38 parts (P-FET ×2, 2N7002, 1N5819 ×2–3, SOT-23 adapters, 2.4 kΩ, 100 kΩ)
- [ ] After parts: B2b incl. **slow Qi fade** test (B2b.4b), B3 incl. **3V3 min under BLE bursts at 3.4/3.5 V**,
      B6.4 incl. SYS/3V3 scope at the RING_EN edge, VIN_DET threshold (O35)
- [ ] Replace the generic P-FET in `sim/models.lib` with the bought part's vendor model; rerun
- [ ] B8 thermal in the PLA base; B9 interference + charge-induced zero drift · O2/C11 HX711 pocket height (B0.3)

## Hard-won facts / gotchas
- Strapping GPIO2/8/9: nothing may pull them LOW at reset. GPIO8 = blue LED, GPIO9 = BOOT.
- Deep-sleep wake only on GPIO0–5; ADC1 only GPIO0–4. GPIO21 = UART0 TX toggles during ROM boot.
- WS2812B V_IH = 0.7 × VDD: OK on battery (≤ 4.2 V), NOT on external power (SYS ≈ 4.4–5.3 V).
- Never power the ring from the SuperMini 3V3 LDO. Never charge on the stock 1.2 kΩ R_PROG (1 A, ≈ 1.3 W).
- Without the power path, do not charge with a load on TP4056 OUT (termination never sees the cell current alone).
- A Schottky in the battery path costs ≈ 0.35 V → use the P-FET. On Qi, SYS ≈ 3.6–4.3 V → detect charging via VIN_DET, not the SYS ADC.
- The Q1 handover speed is set by **C_IN × R_PD on IN+**, not by the 470 µF. A charging TP4056 drains C_IN quickly (fast
  handover). A slow source fade or a terminated charger does not (slow handover on the body diode).
- The rev C ring switch-on spike comes from **ESR × inrush**, not from charge sharing (60–90 mV). Wiring inductance helps on the real board.
- Ring switch: drive DIN LOW before cutting ring power. Keep the 470 µF before the switch.
- Sleep floor dominates runtime; active events ≈ 4 mAh/day. No metal near the Qi coil; no conductive pad toward the load cell.
- Never connect SuperMini USB while SYS feeds its 5V pin (until B0.6).
- Long OneDrive paths break QSPICE/Windows exes → run sims from `%TEMP%\sbsim` / `%TEMP%\sbq`.

## Key files
- `electronics/proposals/custom_pcb_feasibility.md`: Feasibility study for custom carrier PCB (architecture, costs ₩35k–₩75k, wiring replacement, timeline)
- `electronics/schematics.md`: pin map (§1), power budget (§2), power path + sim findings (§3.1), ring switch + soft start (§3.6), HX711 (§3.7), thermal (§3.8)
- `electronics/components_datasheets.md`: tagged parameters, lab-bin list, P-FET selection rule (§8)
- `electronics/bench_test_plan.md`: Day 1 table, B0–B9 (B2b.4 slow-fade, B3 burst-dropout, B6.4 switch-on scope added)
- `electronics/sim/`: `README.md` (how to run, criteria, limits), `power_path.cir`, `ring_switch.cir`, `models.lib`, `run_checks.py`
