# Firmware Architecture & Finite State Machine (FSM)

**Owner:** firmware-expert · **Updated:** 2026-10-28 · Matches `src/SmartBottle/` as compiled for
`esp32:esp32:esp32c3:CDCOnBoot=cdc` (core 3.3.12). Every number below is a named constant in `config.h`;
values tagged *assumed* are Stage 2 starting values. Math: `docs/mathematical_models.md`. Pins: `electronics/schematics.md` §1 rev C.
BLE: `ble_protocol.md`.

Wokwi build (`-DSMARTBOTTLE_SIM`, `sim/README.md` §3): same FSM, but BLE never starts, light sleep is off, the HX711
uses a sim counts/g, and the low-battery shutdown halts until a button press and then restarts instead of deep sleep.
Everything below describes the hardware build.

Feedback: WS2812B ring (powered through RING_EN only while it displays) + phone app over BLE. No OLED, buzzer, ERM or LDR.

---

## 1. Software profile

| Item | Value |
|---|---|
| MCU / framework | ESP32-C3 SuperMini, Arduino core 3.x (FreeRTOS underneath, single `loop()` task) |
| Loop model | Non-blocking, `millis()`-based; no `delay()` in the state machine |
| Sensor rates | IMU 20 Hz while settling (window N = 30 → 1.5 s); HX711 10 SPS (module RATE pin) |
| Idle | Light sleep (RAM kept), wake on 1 s timer, IMU INT (GPIO0 HIGH) or button (GPIO3 LOW). Skipped while a USB serial host is connected or the BLE radio is on |
| Persistence | NVS namespace `smartbottle`: `cpg` (float counts/g), `offset` (int32 raw counts), `goal` (uint16 mL), `tz` (int16 min) |
| BLE | NimBLE GATT service (intake / goal / time), radio on only in windows (`ble_protocol.md` §1) |
| Shutdown | Deep sleep at VBAT < 3.4 V (5 consecutive 1 s checks); button wakes → reboot |

### Modules
| File | Responsibility |
|---|---|
| `config.h` | Pin map rev C + every threshold/timing constant + BLE UUIDs |
| `load_cell.*` | HX711 (RobTillaart lib): read only when DOUT is LOW; raw window of 10; median, σ(last 5); tare → NVS |
| `imu.*` | MPU-6050: config via Adafruit lib, raw burst read of 0x3B (detects I2C errors), \|a\|, tilt, σ_a, motion INT, 9-clock recovery |
| `led_ring.*` | WS2812B animations (flash / breathe / progress); **one** output function enforces the power cap; RING_EN on at the first frame, off when the animation ends |
| `button.h` | Stable-state debounce, SHORT on release, LONG while held |
| `power.*` | VBAT sense, VIN_DET charge detection, ring gating, light sleep, deep-sleep shutdown |
| `ble_link.*` | BLE window policy, GATT characteristics, thread-safe hand-over of app writes to `loop()` |
| `day_clock.h` | Local-midnight day number + 24 h-after-boot fallback (pure logic, host-tested with g++) |
| `rolling_window.h` | Ring buffer with mean / σ / median |

---

## 2. State diagram

```mermaid
stateDiagram-v2
    [*] --> SETTLING : boot (hasBaseline = false)
    SETTLING --> IDLE : valid reading (classify) or tare done
    SETTLING --> IDLE : no rest within 60 s (motionPending kept)
    IDLE --> SETTLING : IMU motion INT / |a| or tilt out of gate on 1 s tick
    IDLE --> SETTLING : 60 s periodic re-read (drift tracking)
    IDLE --> SETTLING : long press (tare request)
    SETTLING --> CHARGING : charging detected
    IDLE --> CHARGING : charging detected
    COOLDOWN --> CHARGING : charging again
    CHARGING --> COOLDOWN : charger removed
    COOLDOWN --> SETTLING : 120 s elapsed (pre-charge baseline kept)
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

Then: if a tare is pending → tare; else the median of 10 readings (net grams) goes to the classifier (§4).
Earliest valid reading ≈ 3 s after the base is set down (1.5 s to fill σ_a + 1.5 s hold).
Timeout 60 s without rest → IDLE, `motionPending` stays set, retry at the next periodic check.

### 3.2 IDLE
- If GPIO0 is HIGH, read INT_STATUS (clears the latch); motion → SETTLING.
- Every 1 s: one IMU sample as a backup for the INT line; out of gate → SETTLING.
- Every 60 s since the last valid reading → SETTLING (periodic re-read).
- Otherwise, if the ring is idle and the button is released: light sleep until the next tick.

### 3.3 CHARGING / COOLDOWN (decisions O24/O28, 2026-10-19)
- **Charging = VIN_DET (GPIO20) HIGH** (Qi or USB-C present). Enters on the first HIGH check; leaves after
  2 consecutive LOW checks (1 s apart), so a short Qi drop-out does not start a cool-down. While HIGH the
  GPIO1 divider measures SYS (fed from IN+), not the cell, so VBAT is not read and the low-battery count is held at 0.
- CHARGING: weighing and tare locked; ring off (V_IH not met at SYS 4.4–4.7 V); BLE on. The **pre-charge
  baseline is kept**, and `motionPending` is set (the base was handled to put it on the pad).
- COOLDOWN: 120 s thermal settle; tare refused; plugging in again returns to CHARGING (the timer restarts). Then →
  SETTLING; the first valid reading is classified against the **pre-charge baseline**, so a drink taken before
  or during charging is counted (§4). If there was no baseline before charging, that reading sets it.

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
| Button GPIO3 | Debounce: level accepted after 30 ms stable. **Short (< 1.5 s, on release):** ring shows today's progress for 3 s (lit LEDs = round(24 × intake/goal), blue; all green when the goal is reached; one dim pixel at 0 %) and opens a 120 s BLE window. **Long (≥ 1.5 s, fires while held):** tare request → SETTLING; tare = median raw of 10 readings at rest → offset saved to NVS, baseline = 0, white flash. Refused (red flash) while charging/cooling down; red flash if no rest within 10 s |
| Power, every 1 s | VIN_DET HIGH → CHARGING (§3.3), VBAT not read. Otherwise VBAT = 2 × `analogReadMilliVolts(GPIO1)` (avg of 8). < 2.5 V → NO_SENSE (divider absent, no gating); > 4.4 V → EXT_SUPPLY (bench USB on the 5V pin, no gating); < 3.5 V → ring off (on again ≥ 3.6 V); < 3.4 V ×5 → HX711 power-down, IMU sleep, deep sleep |
| BLE | Radio on while charging (+120 s after), 120 s after boot and after each short press, while connected (≤ 5 min on battery). App writes (goal, time) are posted by the NimBLE task and applied in `loop()`: goal 250–6000 mL → NVS; time → `settimeofday()`, tz → NVS. Intake characteristic notifies on change |
| Day / reminder | Daily total resets at **local midnight** once the app has set the clock (O27); until then every 24 h after boot. Daily goal default 2000 mL, app-adjustable (O26). 45 min without a drink (and not charging) → amber breathing 4 s, timer restarts |
| Ring | 50 Hz frames. Cap: every channel × 64/255, then the summed estimate (20 mA per channel at 255, *assumed*) is scaled down to ≤ 150 mA. RING_EN (GPIO21) goes HIGH at the first frame, which waits 2 ms (*assumed*) for VDD; it goes LOW when the animation ends. DIN is LOW between frames (RMT idle), so VDD is never cut with DIN high |

---

## 6. I2C lock-up recovery (MPU-6050)
`Wire.setTimeOut(50 ms)`. After 3 consecutive failed reads (at most once per 5 s): `Wire.end()`, 9 SCL pulses
(5 µs/5 µs) with SDA as input, STOP condition, `Wire.begin()`, full MPU-6050 re-config (blocks ~0.2 s, fault path only).

---

## 7. Known limitations (see `STATUS.md`)
- No intake log upload; the daily total lives in RAM (lost on shutdown/reset).
- BLE only in windows (no automatic light sleep in the core build). Each window leaks the library's BLEService
  object (~0.5 kB, *estimated*); the `[BLE] on/off` log lines print free heap so the bench can measure it.
- HX711 stays powered in light sleep (≈ 1.5 mA + 3.3 mA bridge), so readings are ready on wake. With the ring
  switch the ring's 12–24 mA quiescent current is gone, so the HX711 + bridge is now the largest idle load.
- IMU mounting axis is open (interfaces.md §4): `IMU_UP_AXIS`/`IMU_UP_SIGN` assume +Z up.
