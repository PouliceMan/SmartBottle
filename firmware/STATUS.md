# Firmware — STATUS (2026-11-11)

## Current state
- **Tier 0 target (2026-12-01) = `SMARTBOTTLE_MVF` build on rev Z hardware** (PROJECT_STATE §2.5). Build variants
  and hardware flags: `config.h` §0, `architecture_fsm.md` §1.1. Default hardware = rev Z (no power path, ring
  always powered + all-off frame, VIN_DET fitted, GPIO21 untouched/reserved); `-DSMARTBOTTLE_HW_REV_C` = Tier 2.
- All three variants compile for `esp32:esp32:esp32c3:CDCOnBoot=cdc`, `--warnings all`, 0 warnings (2026-11-03):

| Build | Flash (of 1 310 720 B) | Global RAM (of 327 680 B) |
|---|---|---|
| full (BLE, sleep, rev Z) | 717 301 B (54 %) | 20 600 B (6 %) |
| MVF (`-DSMARTBOTTLE_MVF`) | 408 068 B (31 %) | 16 716 B (5 %) |
| Wokwi (`-DSMARTBOTTLE_SIM`) | 400 856 B (30 %) | 16 544 B (5 %) |
| bench sketches (unchanged) | 297–336 kB | 4 % |

- **`bench_trio` (2026-11-11):** HX711 + MPU-6050 + TP4056 (VIN_DET, SYS) combined; PASS/FAIL self-check, 1 Hz status,
  `t | c <g> | s | p | h`, 115200 baud, reads NVS only. Compiles (373 758 B, 0 warnings); not run on hardware.
- **O43 (1 A charging) implemented:** COOLDOWN exits when two 60 s rest readings differ < 0.5 g (≥ 120 s, ≤ 20 min,
  all assumed), `cooldown_rule.h`, host-tested (`test/host/test_cooldown_rule.cpp`, 7 cases incl. millis wrap).
  Charging-load rule: ring off, HX711 powered down, no radio for the whole charge on rev Z, 80 MHz CPU in MVF.
  `[THERM]` log (MPU-6050 die temperature + weight + step) while charging/cooling = B8 thermal log.
- Boot logs hardware rev, build and `esp_reset_reason()` (BROWNOUT flagged).
- MVF: BLE + light sleep compiled out; IMU optional → load-cell-only rest gate + 5 g step motion check if missing.
- O24/O28 lock + pre-charge baseline, O26 goal (NVS), O27 BLE time / midnight reset: unchanged (full build).
- **Never run on hardware.** `day_clock.h`, `rolling_window.h`, `cooldown_rule.h` host-tested with g++. Wokwi never run.

## Toolchain (installed 2026-10-17)
| Item | Version |
|---|---|
| arduino-cli (bundled with Arduino IDE) | 1.5.1 |
| `esp32:esp32` core (Espressif index); BLE = core `BLE` lib on NimBLE | 3.3.12 |
| HX711 (Rob Tillaart) / Adafruit MPU6050 (+ BusIO 1.17.4, Unified Sensor 1.1.15) / Adafruit NeoPixel | 0.6.5 / 2.2.9 / 1.15.5 |

Compile from a short cwd (`%TEMP%`), separate `--build-path` per variant (a clean build takes minutes):
`arduino-cli compile --fqbn esp32:esp32:esp32c3:CDCOnBoot=cdc --warnings all --build-path %TEMP%\sbb_mvf --build-property "compiler.cpp.extra_flags=-DSMARTBOTTLE_MVF" <FW>/src/SmartBottle`

## Open tasks
- [ ] Run `bench_trio` on the current wiring; record the self-check result, σ in counts/g, VIN_DET plug/unplug.
- [ ] Bench, in order: `bench_hello` (B1) → `bench_button` → `bench_ws2812b` (cap current, all-off current = rev Z
      quiescent; skip `e`/RING_EN on rev Z) → `bench_mpu6050` (WHO_AM_I, offsets, axis, σ_a, INT) → `bench_hx711`
      (noise σ, calibrate with 2–3 known masses → NVS) → **main sketch MVF on USB** (Tier 0 core) → MVF on battery
      (VIN_DET plug/unplug, lock, cool-down, `[THERM]`, charging current/termination at B2/B8) → `bench_power`
      only for rev C (Tier 2).
- [ ] Tune the *assumed* constants: σ gates, `LC_MOTION_G`, cool-down (0.5 g / 120 s / 20 min, from B8 log),
      `LC_DEFAULT_COUNTS_PER_G`, `TUMBLER_ABSENT_G`, motion INT threshold.
- [ ] Measure: system current while charging (target ≤ 50 mA, rev Z) and idle (runtime ≥ 1 day).
- [ ] Tier 1: BLE with nRF Connect (goal → NVS, time → `[DAY]`), heap over ≥ 50 windows (leak O35);
      persist the daily total to NVS; light sleep on battery.
- [ ] Tier 2: rev C flags on hardware, intake log upload, multi-point calibration.

## Hard-won facts / gotchas
- arduino-cli: `C:\Program Files\Arduino IDE\resources\app\lib\backend\resources\arduino-cli.exe`; user dir is the
  OneDrive `Dokumenter\Arduino` (libraries there), core in `%LOCALAPPDATA%\Arduino15`.
- Build flags go in `compiler.cpp.extra_flags` (never `build.extra_flags`: the C3 board entry uses it).
- `CDCOnBoot=cdc`. GPIO20/21 are UART0 RX/TX (IDF console, log level ERROR): never `Serial0.begin()`.
  Rev C: `pinMode()` takes GPIO21 off the UART; rev Z never touches GPIO21.
- Core sdkconfig: NimBLE, **no `CONFIG_PM_ENABLE`, no BT modem sleep** → BLE cannot stay up in light sleep;
  hence windows + `BLEDevice::deinit(false)`. Leak: `~BLEService` private → ~0.5 kB/window (estimated).
- `setCpuFrequencyMhz` is used only when BLE is compiled out (no frequency switch under a running radio).
- Rev Z: system load comes out of the TP4056 charge current; above its C/10 the charger may never terminate.
- VIN_DET: no internal pull-down (≈ 45 kΩ would pull 4.4 V in below V_IH with the 11 k / 20 k divider).
- Arduino.h `#define EXTERNAL 0`. Adafruit `getEvent()` always returns true → raw `Wire` reads (accel, temp 0x41).
- Light sleep drops the USB-Serial-JTAG link → `Power::lightSleep()` skips sleep while `HWCDC::isConnected()`.
- Bench power: VBAT < 2.5 V → NO_SENSE, > 4.4 V → EXT_SUPPLY (no gating). **Never connect SuperMini USB and the
  battery together** until B0.6 (O14). Without the VIN_DET divider set `VIN_DET_FITTED = false`.
- HX711 PD_SCK HIGH > 60 µs powers it down; settling after power-up ≈ 400 ms at 10 SPS.
- Ring: full white at 64/255 ≈ 361 mA (estimate) → limiter keeps ≤ 150 mA.
- MPU-6050 motion INT is latched; clear it (INT_STATUS read) before light sleep.
- ESP32-C3 deep sleep wipes RAM → idle is light sleep; deep sleep only for the low-battery shutdown.
- Bash tool: heredocs with quotes / `\n` inside C strings get mangled → use the Edit/Write tools for code.
- HX711 lib: DOUT is `INPUT_PULLUP` (unwired = never ready); `read()` blocks, so call it only after `is_ready()`.

## Key files
- `src/SmartBottle/SmartBottle.ino` — FSM, classifier, charge/cool-down, BLE/day handlers; modules `config.h`,
  `load_cell.*`, `imu.*`, `led_ring.*`, `button.h`, `power.*`, `ble_link.*`, `cooldown_rule.h`, `day_clock.h`,
  `rolling_window.h`.
- `src/bench/bench_{hello,button,ws2812b,mpu6050,hx711,power,trio}/` — Stage 2 bench sketches (`trio` = combined).
- `test/host/test_cooldown_rule.cpp` — g++ host test (command in the file header).
- `sim/` — Wokwi project (optional). `architecture_fsm.md` — FSM, variants, timing. `ble_protocol.md` — GATT.
- `../electronics/schematics.md` §1 — pin map (source of truth). `../docs/mathematical_models.md` — gates, classifier.
