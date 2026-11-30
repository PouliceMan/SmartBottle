# Electronics — STATUS

**Updated:** 2026-11-23 · Owner: electronics-expert

## Current state
- **Tier 0 (by 2026-12-01) = rev Z, zero purchase** (`schematics.md` §3.1.0): system on TP4056 OUT+ (SYS = VBAT ≤ 4.2 V),
  no power path, ring always on SYS with firmware all-off, VIN_DET divider (2 × 10 k / 3 × 10 k, k = 0.600, 2026-11-30) from the TP4056 IN+ point,
  SYS divider 10 k + 10 kΩ on GPIO1 (2026-11-30), GPIO21 unconnected (reserved). USB-C charging only. All parts in hand.
- **Charging: stock 1 A** (R_PROG 1.2 kΩ, no swap), termination 100 mA, ≈ 1.3 h, charger ≥ 2 A. First charge supervised,
  stop at cell ≥ 42 °C. Qi charging = Tier 2 (RX and D1 overloaded at ≈ 1.1 A).
- Thermal at 1 A on USB-C: TP4056 0.8–1.45 W (peak at the start of CC), base total ≈ 1.1–1.95 W, ΔT_air ≈ 6–16 K (assumed).
- Pin map rev C in `schematics.md` §1 unchanged in function: GPIO0 IMU INT · 1 SYS ADC · 3 button · 4/5 I²C · 6 DIN ·
  7 HX711 DOUT · 10 PD_SCK · 20 VIN_DET · 21 RING_EN (Tier 2 only). GPIO2/8/9 and 18/19 carry nothing external.
- Tier 2 (documented, not built): rev C P-FET power path (§3.1.1), ring switch (§3.6), rev D D3 + soft start, Qi charging.
- Bench plan reordered for Tier 0 (`bench_test_plan.md`): B0 → B1 → B4 → B5 → B7 → B2 (1 A) → **B2Z** (termination with a
  38 mA load) → B3 → B6 → B8.3Z (USB-C charge in the PLA base) → B9. No scope: brownout counts (`esp_reset_reason()`, 20 trials).
- DeviceMart parts arrived 2026-10-26. Measured so far: cell label + 3.93 V rest; TP4056 "4056 V107" with DW01A + FS8205A (visual).
- SPICE set `electronics/sim/` (QSPICE-checked, ngspice not installed) applies to the Tier 2 circuit only.
- CAD v4.4 harness (`schematics.md` §3.7): HX711 along X, analog pads at +X under hole C (12.7, −26.4; 2026-11-30), digital at −X under hole B; IMU wires on the Part 4 floor under the cell, taped flat (2026-11-26); button pair via the
  trough to hole B. Load-cell cable exits +X (seen on the part). Pad order is unverified, check at B0.

## Open tasks
- [ ] **B0**, esp. B0.4 (IN+ solder point, CC resistors) and **B0.6 VBUS → 5V diode** (O14)
- [ ] B2 1 A charge log (10 A jack, tape patches) · B2Z termination with load
- [ ] B3 Tier 0 MVF current: **runtime risk**, estimate 43–62 mA always-awake → 14–20 h < 1-day target (§2.6)
- [ ] B6 ring all-off current (sets runtime) · B8.3Z closed-base charge (R11, R20) · B9 drift after charging (COOLDOWN)
- [ ] O2/C11 HX711 pocket height (B0.3) · harness plan for the Ø86 × 14 mm base (cut SuperMini headers, solder wires)
- [ ] Tier 2 only: Qi with an input limit, power path, ring switch, rev D, ngspice run, vendor P-FET model

## Hard-won facts / gotchas
- Strapping GPIO2/8/9: nothing may pull them LOW at reset. GPIO8 = blue LED, GPIO9 = BOOT.
- Deep-sleep wake only on GPIO0–5; ADC1 only GPIO0–4. GPIO21 = UART0 TX toggles during ROM boot.
- WS2812B V_IH = 0.7 × VDD: OK whenever VDD ≤ 4.2 V → always OK in rev Z; NOT on rev C external power (4.4–5.3 V).
- Never power the ring from the SuperMini 3V3 LDO.
- Rev Z: average system load ≤ 50 mA while VIN_DET is HIGH (ring off, HX711 down) or the TP4056 never terminates.
  Micro-cycling 4.05–4.2 V while plugged in is accepted.
- **Rev Z wires SYS to the cell: flash only with the battery switch OFF** (switch cell+ ↔ TP4056 B+, 2026-11-30; a SuperMini VBUS diode would charge the cell
  directly from USB).
- Never tie the cell B− to GND (bypasses DW01A/FS8205A protection); system ground is OUT− only.
- TP4056 has no input current limit: laptop USB ports sag or trip at 1 A. Use the meter's 10 A jack for charge current.
- IR thermometer reads glossy pouch/IC low → measure on a tape patch.
- VIN_DET at 5.5 V input = 3.30 V (≤ 3.43 V at ±5 % worst case); the old 1 k + 10 k / 20 k could reach 3.67 V. Still no chargers above 5.5 V.
- MVF build (BLE + sleep off) with the ring floor drains the cell in under a day unless current is trimmed.
- Rev C (Tier 2): handover speed set by C_IN × R_PD on IN+; slow Qi fade sits on the Q1 body diode; ring inrush is ESR × inrush.
- No metal near the Qi coil; no conductive pad toward the load cell; TP4056 ≥ 5 mm from the LiPo (assumed).
- Long OneDrive paths break QSPICE/Windows exes → run sims from `%TEMP%\sbsim` / `%TEMP%\sbq`.

## Key files
- `electronics/schematics.md`: pin map (§1), power budget + 1 A charging (§2), rev Z (§3.1.0), rev C Tier 2 (§3.1.1),
  ring switch Tier 2 (§3.6), HX711 (§3.7), thermal at 1 A (§3.8)
- `electronics/diagrams/`: rev Z block + full wiring diagrams (SVG, PNG 2× for slides); `schematics.md` text wins
- `electronics/bench_test_plan.md`: Tier 0 order, gotchas, B0–B9 (B2Z new, Tier 2 steps marked)
- `electronics/components_datasheets.md`: tagged parameters, kit parts, Tier 2 parts list (§8)
- `electronics/sim/`: Tier 2 power-path and ring-switch decks, `run_checks.py`
- `electronics/proposals/custom_pcb_feasibility.md`: custom carrier PCB study (not pursued for Tier 0)
