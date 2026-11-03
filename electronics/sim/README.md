# electronics/sim — analogue / power simulation

**Owner:** electronics-expert · **Created:** 2026-10-28 · Circuit basis: `electronics/schematics.md` rev C §3.1 (power
path) and §3.6 (ring switch). The digital side (FSM, BLE, pixels) is covered by the firmware Wokwi project, not here.

## Files
| File | What it does |
|---|---|
| `models.lib` | Device models (1N5819, generic AO3401A-class P-FET, 2N7002, plug switch). Every source is in the file header |
| `power_path.cir` | ngspice transient: battery → USB-C plug/unplug → Qi on/slow fade, at VB = 3.0/3.4/3.7/4.2 V, normal and full-white-fault ring load; then a mitigation sweep (D3, R_PD 470 Ω) |
| `ring_switch.cir` | ngspice transient: GPIO21 0 → 3.3 V → 0, inrush, SYS droop, Q2 V_GS, Q2 drop, turn-off, at VB = 3.0/3.4/4.2 V, ring 150 mA / 1.44 A; rev C (`SOFT=0`) and the proposed soft start (`SOFT=1`) |
| `run_checks.py` | Plain-Python hand check of the same criteria (DC corners + a 3-state ODE of the switchover), no SPICE needed |

## How to run
**ngspice (not installed on this PC; needs the user's OK to download).**
1. Download the Windows build from the official site **https://ngspice.sourceforge.io/download.html** ("ngspice-NN_64.7z",
   any version ≥ 34 has `alterparam` and VDMOS). Unpack, e.g. to `C:\Spice64`; the console program is `C:\Spice64\bin\ngspice_con.exe`.
2. Run from this folder (copy it to a short path such as `%TEMP%\sbsim` first if the long OneDrive path causes trouble):
   ```
   ngspice_con -b power_path.cir  -o power_path.log
   ngspice_con -b ring_switch.cir -o ring_switch.log
   ```
3. Read the `PASS` / `FAIL` / `MITIGATION` lines in the `.log` files. Waveforms are in `power_path_tran.txt` and
   `ring_switch_tran.txt` (ASCII columns via `wrdata`; all runs appended; the `vbcol`/`faultcol`/`softcol`/`ircol`
   columns tell you which run a row belongs to).

**Python hand check (works now):** `C:\Python314\python.exe run_checks.py` (needs numpy + scipy; run from `%TEMP%` because
of the long path). `--strict` makes the exit code 1 if any check fails.

## Pass / fail criteria
| ID | Criterion | Limit and source |
|---|---|---|
| P1 | 3V3 rail ≥ 3.0 V in steady state and through the switchover, for VB ≥ 3.4 V (firmware cutoff) | ESP32-C3 VDD min 3.0 V (`datasheet`, verify table) |
| P2 | Current from SYS into BAT through Q1 > −100 µA while external power is present | Design intent: cell sees only the TP4056 charge current |
| P3 | GPIO20 ≤ 3.6 V at USB-C 5.5 V; ≥ 2.475 V at the lowest Qi IN+; < 0.825 V 30 ms after unplug | VDD + 0.3 V; V_IH = 0.75 VDD; V_IL = 0.25 VDD (`datasheet` per `schematics.md`, verify) |
| P4 | GPIO1 ≤ 2.5 V whenever it is read (battery mode) | ESP32-C3 ADC 11 dB range (ESP-IDF docs) |
| P5 | Q1 V_GS > 0 (off) on external power | — |
| R1 | Q2 V_GS ≤ −2.5 V when on, at SYS = 3.0 V | R_DS(on) ≤ 0.1 Ω rule point (`components_datasheets.md` §8) |
| R2 | SYS droop at RING_EN rising edge ≤ 0.2 V and 3V3 ≥ 3.0 V (VB ≥ 3.4 V) | Design target (assumed) |
| R3 | Ring rail < 0.5 V within 4 ms of RING_EN LOW | Design target (assumed) |
| R4 | Q2 drop ≤ 50 mV at the 150 mA cap | Keeps the WS2812B V_IH / 3.5 V floor |

## Results so far (2026-10-28)
ngspice itself has **not** been run. The decks were cross-checked by running a converted copy (same circuit and
models, `.control` replaced by `.param`/`.meas`) in **QSPICE**, which is installed on this PC, and with `run_checks.py`.
Both agree to within ≈ 40 mV on every dip.
- **PASS:** reverse current into BAT ≤ 1 µA (rev C) · Q1 off on external power (V_GS = +0.25…+0.40 V) · VIN_DET 2.59–3.55 V
  · GPIO1 ≤ 2.1 V on battery · Q2 fully enhanced at SYS 3.0 V · Q2 drop 9–14 mV at 150 mA · fast USB unplug at VB ≥ 3.7 V.
- **FAIL / design findings:**
  1. **Slow loss of external power (Qi)**: SYS sits on the Q1 body diode (≈ VB − 0.6 V) for 5–8 ms → 3V3 2.80 V at 3.4 V and 2.90–2.94 V
     at 3.7 V. Fix candidate **D3** (a Schottky across Q1): 3.01 V at 3.7 V.
  2. **350 mA radio burst at VB 3.4 V**: 3V3 ≈ 2.94 V with the assumed 1 Ω LDO dropout → measure at B3. If confirmed, use a 3.5 V cutoff.
  3. **Ring hard switch-on**: 9–21 A for ≈ 2 µs, a 0.5–1.0 V SYS spike → fix candidate: **soft start** (100 k / 10 k / 4.7 nF).
  4. **Fault, full white on external power**: D2 would carry 1.8 A (rated 1 A) and the Qi RX 2.3 A → the firmware rule "ring off while VIN_DET HIGH" is safety-relevant.
  5. Marginal: GPIO20 is only 52 mV under 3.6 V at 5.5 V USB-C · the TP4056 has only ≈ 0.1 V headroom on Qi at VB ≈ 4.0 V with a TX burst (charging slows, no fault).

## What these simulations cannot tell us
- **Qi coil coupling and the RX regulator**: the Qi RX is a 5 V source behind 0.25 Ω (`assumed`). Its real fade
  profile, foreign-object shutdown, ripple at 110–205 kHz and pickup in the HX711 wiring are not modelled (bench B8/B9).
- **Real TP4056 behaviour**: CC/CV is a smooth behavioural source. Headroom (0.10 V) and UVLO (3.9 V) are `assumed`. Thermal
  regulation, the TEMP pin, the termination timer, the DW01A/FS8205A protection trips and reverse leakage are missing.
- **Thermal**: there are no temperatures at all. D1/D2/TP4056 dissipation and the drift of the load cell come from `schematics.md` §3.8 and bench B8.
- **Battery**: the cell is a fixed EMF + 0.15 Ω (`assumed`). There is no state-of-charge curve, no RC relaxation and no
  temperature dependence. The PCM resistance is lumped into R_INT.
- **Device models**: the P-FET is a generic level-fit to the selection rule, not an AO3401A. Its body diode and
  capacitances are `assumed`. 1N5819 and 2N7002 use parameter sets from the QSPICE library (typical, not worst-case). There
  is no wiring inductance, so the plug-in and ring inrush peaks (up to 36 A on an ideal USB hot-plug) are upper bounds. The real
  hot-plug overshoot from cable inductance + ceramic C_IN is **not** captured.
- **ESP32-C3**: the load is a current profile. The LDO is an ideal min(3.3 V, SYS − 1 Ω·I) source with no output capacitor, so
  µs spikes pass straight through (pessimistic). The brown-out threshold is unknown, so "3V3 < 3.0 V" means "out of spec", not
  "it resets".
