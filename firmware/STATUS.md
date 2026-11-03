# Firmware — STATUS (2026-10-28)

## Current state
- **Rev C pin map + the 2026-10-19 decisions (O25, O33 firmware part) are implemented.** Everything compiles for
  `esp32:esp32:esp32c3:CDCOnBoot=cdc`, `--warnings all`, **0 warnings** (main sketch clean build):

| Sketch | Flash (of 1 310 720 B) | Global RAM (of 327 680 B) |
|---|---|---|
| `SmartBottle` (main, with BLE) | 715 611 B (54 %), unchanged by the sim flag | 20 544 B (6 %) |
| `SmartBottle` Wokwi build (`-DSMARTBOTTLE_SIM`, BLE compiled out) | 399 160 B (30 %) | 16 504 B (5 %) |
| `bench_hello` / `bench_power` (new 2026-10-28) | 297 858 / 319 428 B | 4 % |
| `bench_ws2812b` / `bench_hx711` / `bench_mpu6050` / `bench_button` | 299 408 / 319 024 / 335 968 / 297 014 B | 4 % |

- **Wokwi sim (`sim/`):** diagram (C3 DevKitM-1, MPU-6050, HX711, ring, button, pot = SYS, switch = VIN_DET,
  LED = RING_EN), `wokwi.toml`, 2 scenarios. Files parse; **never run** (no wokwi-cli/account), see README §2.
- Sim flag `SMARTBOTTLE_SIM` (`config.h` §0): BLE off, light sleep off, sim HX711 counts/g (0.42, assumed),
  NVS scale ignored, shutdown = halt + button -> `esp_restart()`. Hardware build size identical before/after.
- **Not run on hardware.** `day_clock.h` (midnight / 24 h logic) host-tested with g++ (KST midnight edge, negative
  epochs, backwards clock, millis wrap). `rolling_window.h` host-tested earlier.
- O25 VIN_DET (GPIO20) = charging, VBAT read only while LOW; RING_EN (GPIO21) powers the ring only while animating.
  O24/O28 weighing + tare locked while charging, pre-charge baseline kept through the 120 s COOLDOWN.
  O26 goal 2000 mL default, BLE-writable, NVS `goal`. O27 BLE time sync → local-midnight reset (24 h fallback).
- BLE (NimBLE, `ble_protocol.md`) only in radio windows; FSM SETTLING/IDLE/CHARGING/COOLDOWN (`architecture_fsm.md`).

## Toolchain (installed 2026-10-17)
| Item | Version |
|---|---|
| arduino-cli (bundled with Arduino IDE) | 1.5.1 |
| `esp32:esp32` core (Espressif index); BLE = core `BLE` lib on NimBLE | 3.3.12 |
| HX711 (Rob Tillaart) | 0.6.5 |
| Adafruit MPU6050 (+ BusIO 1.17.4, Unified Sensor 1.1.15) | 2.2.9 |
| Adafruit NeoPixel | 1.15.5 |

Compile (from a short cwd, e.g. `%TEMP%`; a full clean build takes several minutes):
`arduino-cli compile --fqbn esp32:esp32:esp32c3:CDCOnBoot=cdc --warnings all <path>/firmware/src/SmartBottle`

## Open tasks
- [ ] First Wokwi run: check the README §2 list, measure the sim counts/g, then run both scenarios with wokwi-cli.
- [ ] Bench, in order: `bench_hello` (B1) → `bench_button` → `bench_ws2812b` (ring current at cap, all-off, and with `e` = RING_EN LOW)
      → `bench_mpu6050` (WHO_AM_I, offsets, mounting axis, σ_a, INT on GPIO0) → `bench_hx711` (noise σ, calibrate) → `bench_power` (B2b/B3, after the FETs) → main sketch.
- [ ] Main-sketch bench checks: VIN_DET plug/unplug on Qi and USB-C (lock, 120 s cool-down, drink counted vs
      pre-charge baseline); BLE with nRF Connect (goal write → NVS after reboot, time write → `[DAY]` at midnight; use tz to
      put midnight a minute away); free heap in the `[BLE] on/off` lines over ≥ 50 windows (leak, see gotchas).
- [ ] Tune the *assumed* constants: σ gates, motion INT threshold, `LC_DEFAULT_COUNTS_PER_G`, `TUMBLER_ABSENT_G`, `RING_POWERUP_MS`.
- [ ] Persist the daily total (+ day number) to NVS (still RAM; lost on shutdown/reset).
- [ ] BLE intake log upload (per-event history). Not started.
- [ ] Multi-point calibration / linearity check.

## Hard-won facts / gotchas
- arduino-cli: `C:\Program Files\Arduino IDE\resources\app\lib\backend\resources\arduino-cli.exe`; user dir is the
  OneDrive `Dokumenter\Arduino` (libraries there), core in `%LOCALAPPDATA%\Arduino15`.
- Board option for SuperMini serial: `CDCOnBoot=cdc`. GPIO20/21 are UART0 RX/TX (IDF console, log level ERROR):
  never `Serial0.begin()`. `pinMode()` takes GPIO21 off the UART. ROM boot output blips RING_EN (harmless, per schematics).
- Core sdkconfig: `CONFIG_BT_NIMBLE_ENABLED=y`, **no `CONFIG_PM_ENABLE`, no BT modem sleep** → BLE cannot stay up in
  light sleep; hence the window policy and full `BLEDevice::deinit(false)` between windows.
- BLE lib leak: `BLEServer` has no destructor and `~BLEService` is private. `stop()` deletes the characteristics;
  the service object (~0.5 kB, *estimated* from sizeof + maps) leaks per window. ≈ 10 windows/day → ≈ 40 kB per
  8-day battery cycle of ~300 kB heap; reboot clears it. Measure on the bench before deciding on a fix.
- VIN_DET: no internal pull-down (≈ 45 kΩ would pull 4.4 V in below V_IH with the 11 k / 20 k divider).
- Arduino.h `#define EXTERNAL 0` (never an identifier). Adafruit `getEvent()` always returns true → raw `Wire` read.
- Light sleep drops the USB-Serial-JTAG link → `Power::lightSleep()` skips sleep while `HWCDC::isConnected()`.
- Bench power: VBAT < 2.5 V → NO_SENSE, > 4.4 V (VIN_DET LOW) → EXT_SUPPLY; both disable gating. **Never connect
  SuperMini USB and the battery together** until B0.6 (O14). Without the VIN_DET divider set `VIN_DET_FITTED = false`.
- HX711 PD_SCK HIGH > 60 µs powers it down; settling after power-up ≈ 400 ms at 10 SPS.
- Ring: full white at 64/255 ≈ 361 mA (estimate) → limiter keeps ≤ 150 mA. NeoPixel RMT ends frames LOW (DIN LOW at RING_EN switch).
- MPU-6050 motion INT is latched; clear it (INT_STATUS read) before light sleep.
- ESP32-C3 deep sleep wipes RAM → idle is light sleep; deep sleep only for the low-battery shutdown. System time survives both.
- Sim build: `--build-property "compiler.cpp.extra_flags=-DSMARTBOTTLE_SIM"` (do NOT override `build.extra_flags`:
  the C3 board entry uses it). Use a separate `--build-path` per variant; `--output-dir sim/build` for Wokwi.
- Wokwi: GPIO20/21 are VIN_DET/RING_EN, so the serial log must come over USB CDC, not UART0 (verify in Wokwi).
- Bash tool: heredocs with `\n` inside C string literals get mangled → write edit scripts with the Write tool.

## Key files
- `src/SmartBottle/SmartBottle.ino` — FSM, classifier, BLE/day handlers; modules `config.h`, `load_cell.*`, `imu.*`,
  `led_ring.*`, `button.h`, `power.*`, `ble_link.*`, `day_clock.h`, `rolling_window.h`.
- `src/bench/bench_{hello,button,ws2812b,mpu6050,hx711,power}/` — Stage 2 bench sketches (usage in each file header).
- `sim/` — Wokwi project (`README.md`, `diagram.json`, `wokwi.toml`, `scenarios/*.yaml`; `build/` is generated).
- `architecture_fsm.md` — FSM, timing, handlers. `ble_protocol.md` — GATT UUIDs, formats, radio windows, day reset.
- `../electronics/schematics.md` §1 — pin map (source of truth). `../docs/mathematical_models.md` — gates and classifier math.
