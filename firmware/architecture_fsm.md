# Firmware Architecture & Finite State Machine (FSM)

**Owner:** firmware-expert · **Updated:** 2026-11-03 · Matches `src/SmartBottle/` as compiled for
`esp32:esp32:esp32c3:CDCOnBoot=cdc` (core 3.3.12). Every number below is a named constant in `config.h`;
values tagged *assumed* are Stage 2 starting values. Math: `docs/mathematical_models.md`. Pins: `electronics/schematics.md` §1.
BLE: `ble_protocol.md`. Build tiers: `docs/PROJECT_STATE.md` §2.5.

Feedback: WS2812B ring + serial log (Tier 0); BLE readout with nRF Connect (Tier 1, no custom app). No OLED, buzzer, ERM or LDR.

---

## 1. Software profile

| Item | Value |
|---|---|
| MCU / framework | ESP32-C3 SuperMini, Arduino core 3.x (FreeRTOS underneath, single `loop()` task) |
| Loop model | Non-blocking, `millis()`-based; no `delay()` in the state machine |
| Sensor rates | IMU 20 Hz while settling (window N = 30 → 1.5 s); HX711 10 SPS (module RATE pin) |
| Idle | Full build: light sleep (RAM kept), wake on 1 s timer, IMU INT (GPIO0 HIGH) or button (GPIO3 LOW); skipped while a USB serial host is connected or the radio is on. MVF/sim: no sleep |
| Persistence | NVS namespace `smartbottle`: `cpg` (float counts/g), `offset` (int32 raw counts), `goal` (uint16 mL), `tz` (int16 min) |
| BLE | Full build only: NimBLE GATT service (intake / goal / time), radio on only in windows (`ble_protocol.md` §1) |
| Shutdown | Deep sleep at VBAT < 3.4 V (5 consecutive 1 s checks); button wakes → reboot |
| Boot log | Hardware revision, build variant, `esp_reset_reason()` (BROWNOUT flagged) |

### 1.1 Build variants and hardware flags (`config.h` §0)
Set with `--build-property "compiler.cpp.extra_flags=-D<FLAG>"`; use a separate `--build-path` per variant.

| Flag | BLE | Light sleep | IMU | Use |
|---|---|---|---|---|
| (none) = full | windows | on | required | Tier 1 |
| `-DSMARTBOTTLE_MVF` | off | off | optional: load-cell-only gate if missing (degraded) | **Tier 0 demo, target 2026-12-01** |
| `-DSMARTBOTTLE_SIM` | off | off | required | Wokwi (`sim/README.md`) |

| Hardware flag | Rev Z (default, Tier 0) | Rev C (`-DSMARTBOTTLE_HW_REV_C`, Tier 2) |
|---|---|---|
| `RING_SWITCH_FITTED` | false: GPIO21 untouched (reserved), ring always powered, all-off frame | true: RING_EN powers the ring only while animating |
| `BLE_ON_WHILE_CHARGING` | false (charging-load rule) | true |
| `VIN_DET_FITTED` | true (both revisions) | true |
| SYS rail | = VBAT (TP4056 OUT, no power path) | IN+ via D2 while external power is present |

### Modules
| File | Responsibility |
|---|---|
| `config.h` | Build/hardware flags, pin map, every threshold/timing constant, BLE UUIDs |
| `load_cell.*` | HX711 (RobTillaart lib): read only when DOUT is LOW; raw window of 10; median, σ(last 5); tare → NVS; power-down |
| `imu.*` | MPU-6050: config via Adafruit lib, raw burst read of 0x3B (detects I2C errors), \|a\|, tilt, σ_a, motion INT, die temperature (0x41), 9-clock recovery |
| `led_ring.*` | WS2812B animations (flash / breathe / progress); **one** output function enforces the power cap; RING_EN (rev C) on at the first frame, off when the animation ends |
| `button.h` | Stable-state debounce, SHORT on release, LONG while held |
| `power.*` | VBAT sense, VIN_DET charge detection, ring gating, light sleep, deep-sleep shutdown |
| `ble_link.*` | BLE window policy, GATT characteristics, thread-safe hand-over of app writes to `loop()` |
| `cooldown_rule.h` | COOLDOWN exit rule (pure logic, host test `test/host/test_cooldown_rule.cpp`) |
| `day_clock.h` | Local-midnight day number + 24 h-after-boot fallback (pure logic, host-tested with g++) |
| `rolling_window.h` | Ring buffer with mean / σ / median |

---

## 2. State diagram

```mermaid
stateDiagram-v2
    [*] --> SETTLING : boot (hasBaseline = false)
    SETTLING --> IDLE : valid reading (classify) or tare done
    SETTLING --> IDLE : no rest within 60 s (motionPending kept)
    IDLE --> SETTLING : IMU motion INT / |a| or tilt out of gate on 1 s tick (no IMU: weight step > 5 g)
    IDLE --> SETTLING : 60 s periodic re-read (drift tracking)
    IDLE --> SETTLING : long press (tare request)
    SETTLING --> CHARGING : charging detected
    IDLE --> CHARGING : charging detected
    COOLDOWN --> CHARGING : charging again
    CHARGING --> COOLDOWN : charger removed
    COOLDOWN --> SETTLING : weight stable (>= 120 s) or 20 min limit (pre-charge baseline kept)
```

The 2026-10-17 baseline bug (O15: `motionFlag = false` and baseline 0 at boot → no reading ever evaluated) is
removed: boot starts in SETTLING with `hasBaseline = false`, and the first valid reading becomes the baseline.

---

## 3. States

### 3.1 SETTLING (sensors running, waiting for a valid reading)
On entry both windows are cleared, so only samples from this settling period count.
Every IMU sample (20 Hz): if \|a\| or tilt is out of gate → `motionPending = true`. If the IMU gate fails, the
load-cell window is cleared too (samples taken while moving never reach the median).

**Valid reading** (mathematical_models.md §2.2), all of:
- IMU gate: σ_a window full (30 samples), \|\|a\| − 1 g\| < 0.04 g, θ_tilt ≤ 3.0°, σ_a < 0.05 m/s², **held ≥ 1.5 s**;
- load-cell (slosh) gate: σ of the last 5 HX711 readings ≤ 0.30 g, and 10 readings in the window.

**MVF without an IMU** (`IMU_OPTIONAL`, degraded, TC-S02 not claimed): the slosh gate alone must hold ≥ 1.5 s;
a failed slosh gate clears the window and sets `motionPending`. No tilt compensation.

Then: if a tare is pending → tare; else the median of 10 readings (net grams) goes to the classifier (§4).
Earliest valid reading ≈ 3 s after the base is set down (1.5 s to fill σ_a + 1.5 s hold).
Timeout 60 s without rest → IDLE, `motionPending` stays set, retry at the next periodic check.

### 3.2 IDLE
- If GPIO0 is HIGH, read INT_STATUS (clears the latch); motion → SETTLING.
- Every 1 s: one IMU sample as a backup for the INT line; out of gate → SETTLING.
- No IMU (MVF): every HX711 sample is compared with the last valid reading; > 5 g for 3 samples (*assumed*) → SETTLING.
- Every 60 s since the last valid reading → SETTLING (periodic re-read).
- Otherwise (IMU in use, ring idle, button released, radio off): light sleep until the next tick.

### 3.3 CHARGING / COOLDOWN (O24/O28 2026-10-19, O43 2026-11-03)
- **Charging = VIN_DET (GPIO20) HIGH** (rev Z: USB-C on the TP4056, 1 A; Qi is Tier 2). Enters on the first HIGH
  check; leaves after 2 consecutive LOW checks (1 s apart). While HIGH, VBAT is not read (rev C: GPIO1 sees SYS
  from IN+; rev Z: it sees the cell terminal under charge) and the low-battery count is held at 0.
- CHARGING: weighing and tare locked; the **pre-charge baseline is kept**, `motionPending` is set.
  **Charging-load rule (O43):** on rev Z the system load is subtracted from the TP4056 charge current and must stay
  below its C/10 termination current, target ≤ 50 mA: ring off, HX711 powered down, radio only in button/boot
  windows (`BLE_ON_WHILE_CHARGING`), CPU at 80 MHz when no radio can run (MVF). A `[THERM]` line with the MPU-6050
  die temperature is logged at plug-in, every 60 s and at unplug (B8 thermal log).
- COOLDOWN: HX711 powered up; tare refused; plugging in again returns to CHARGING (the rule restarts). Every 60 s
  one rest reading (both gates) is taken and logged (`[THERM] cool ... w, step, MPU`). Exit to SETTLING when two
  consecutive rest readings differ by **< 0.5 g** and **≥ 120 s** have passed, or at **20 min** regardless
  (all *assumed*, tune at B8). Rationale: 0.8–1.45 W in the TP4056; the base's thermal time constant is estimated at
  1.7–3.3 h (*assumed*: ≈ 300 J/K, 20–40 K/W), so a timer cannot wait for a full cool-down; the classifier only needs
  the residual drift to be well below `DRINK_MIN_ML` = 15 mL. The first valid reading afterwards is classified
  against the **pre-charge baseline**, so a drink taken before or during charging is counted (§4).
  If there was no baseline before charging, that reading sets it.

---

## 4. Classifier (mathematical_models.md §3), water 1 g = 1 mL

Tilt compensation first: m = m_meas / cos θ for 0.5° ≤ θ ≤ 3.0°.

| Condition (ΔV = baseline − reading) | Action |
|---|---|
| reading < −100 g (*assumed*) | tumbler unclamped → `hasBaseline = false`, no event |
| no baseline yet | baseline = reading, no event (boot, tumbler re-clamped) |
| ΔV ≥ 15 mL | **drink**: daily total += ΔV, baseline = reading, reminder timer reset, green flash 600 ms |
| ΔV ≤ −30 mL | **refill**: baseline = reading, cyan flash 800 ms |
| otherwise, no motion since the last reading | drift/condensation: baseline = reading (absorbed) |
| otherwise, after motion | disturbance: discarded, baseline kept (small sips accumulate until ≥ 15 mL) |

Because the periodic re-read also classifies, straw sips and refills done without lifting the base are caught.

---

## 5. Asynchronous handlers (run every loop, any state)

| Handler | Behaviour |
|---|---|
| Button GPIO3 | Debounce: level accepted after 30 ms stable. **Short (< 1.5 s, on release):** ring shows today's progress for 3 s (lit LEDs = round(24 × intake/goal), blue; all green when the goal is reached; one dim pixel at 0 %) and opens a 120 s BLE window (full build). **Long (≥ 1.5 s, fires while held):** tare request → SETTLING; tare = median raw of 10 readings at rest → offset saved to NVS, baseline = 0, white flash. Refused (red flash) while charging/cooling down; red flash if no rest within 10 s |
| Power, every 1 s | VIN_DET HIGH → CHARGING (§3.3), VBAT not read. Otherwise VBAT = 2 × `analogReadMilliVolts(GPIO1)` (avg of 8). < 2.5 V → NO_SENSE (divider absent, no gating); > 4.4 V → EXT_SUPPLY (bench USB on the 5V pin, no gating); < 3.5 V → ring off (on again ≥ 3.6 V); < 3.4 V ×5 → HX711 power-down, IMU sleep, deep sleep |
| BLE (full build) | Radio 120 s after boot and after each short press, while connected (≤ 5 min on battery); rev C also while charging (+120 s after). App writes (goal, time) are posted by the NimBLE task and applied in `loop()`: goal 250–6000 mL → NVS; time → `settimeofday()`, tz → NVS. Intake characteristic notifies on change |
| Day / reminder | Daily total resets at **local midnight** once the clock is set over BLE (O27); until then every 24 h after boot (always the case in MVF). Daily goal default 2000 mL (O26). 45 min without a drink (and not charging) → amber breathing 4 s, timer restarts |
| Ring | 50 Hz frames. Cap: every channel × 64/255, then the summed estimate (20 mA per channel at 255, *assumed*) is scaled down to ≤ 150 mA. Rev C: RING_EN (GPIO21) HIGH at the first frame (2 ms VDD wait, *assumed*), LOW when the animation ends; DIN is LOW between frames. Rev Z: one all-off frame at boot and after each animation |

---

## 6. I2C lock-up recovery (MPU-6050)
`Wire.setTimeOut(50 ms)`. After 3 consecutive failed reads (at most once per 5 s): `Wire.end()`, 9 SCL pulses
(5 µs/5 µs) with SDA as input, STOP condition, `Wire.begin()`, full MPU-6050 re-config (blocks ~0.2 s, fault path only).
In MVF a missing IMU is not retried in IDLE (load-cell gate instead).

---

## 7. Known limitations (see `STATUS.md`)
- No intake log upload; the daily total lives in RAM (lost on shutdown/reset).
- BLE only in windows (no automatic light sleep in the core build). Each window leaks the library's BLEService
  object (~0.5 kB, *estimated*); the `[BLE] on/off` log lines print free heap so the bench can measure it.
- Rev Z: the ring's 12–24 mA quiescent current (*assumed*) is always drawn → runtime ≈ 1–3 days (Tier 0 target ≥ 1 day).
  Rev C removes it; the HX711 + bridge (≈ 1.5 mA + 3.3 mA) then becomes the largest idle load.
- Charging-load ≤ 50 mA on rev Z is an estimate (MCU awake + ring quiescent + IMU); measure at B2/B8.
- IMU mounting axis is open (interfaces.md §4): `IMU_UP_AXIS`/`IMU_UP_SIGN` assume +Z up.
