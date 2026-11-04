# SmartBottle — Wokwi simulation (digital side only)

**Status (2026-11-03):** optional (Tier 0 is bench-first). Files written, sim build compiles, `diagram.json` / scenarios / `wokwi.toml` parse.
**Never run:** no wokwi-cli, VS Code extension or Wokwi account was available. Everything marked
**verify in Wokwi** is from memory of the Wokwi part docs, not checked.

## 1. What it covers and what it cannot

| Covered (digital behaviour of the real main sketch) | Not covered (use the bench / ngspice instead) |
|---|---|
| Boot, module init, serial log format | Power path, P-FET/diode, TP4056, Qi RX (electronics-expert simulates these in ngspice) |
| FSM SETTLING / IDLE / CHARGING / COOLDOWN | Real load-cell noise, drift, creep, temperature effect, HX711 10 SPS timing |
| Button debounce, short press (progress), long press (tare, NVS write) | Real ADC nonlinearity and eFuse calibration (the pot is an ideal 0–3.3 V source) |
| IMU rest gate and tilt gate (move the MPU-6050 sliders) | MPU-6050 motion interrupt on GPIO0 (probably not modelled; the 1 s software check covers it) |
| Classifier: baseline, DRINK, REFILL, drift, disturbance (HX711 weight slider) | Current draw, ring current cap in mA, light/deep-sleep currents, battery runtime |
| Charging lock + cool-down rule: ≥ 120 s, exit when two 60 s rest readings differ < 0.5 g, max 20 min (VIN_DET slide switch) | BLE (Wokwi has no BLE radio; the sim build never starts it) |
| Battery states NO_SENSE / BATTERY / LOW_BATT / shutdown (pot on GPIO1) | Light sleep (disabled in the sim build), the real deep-sleep wake |
| Ring colours/animations; RING_EN LED on GPIO21 only with `-DSMARTBOTTLE_HW_REV_C` (default rev Z never drives GPIO21) | ROM boot blip on GPIO21 is shown but its electrical effect is not |

## 2. Board and wiring

`board-esp32-c3-devkitm-1` stands in for the ESP32-C3 SuperMini: same chip, **same GPIO numbers**, so the rev C
pin map (`../../electronics/schematics.md` §1, `../src/SmartBottle/config.h`) applies unchanged.

| Signal | GPIO | Wokwi part (id) | Notes |
|---|---|---|---|
| IMU SDA / SCL / INT | 4 / 5 / 0 | `wokwi-mpu6050` (`imu1`) | 0x68; set accel X/Y/Z in the part to tilt or "move" the base |
| HX711 DT / SCK | 7 / 10 | `wokwi-hx711` (`hx1`), `type: "5kg"` | weight slider in the part = tumbler + water |
| Ring DIN | 6 | `wokwi-led-ring` (`ring1`), 24 pixels | VCC on 5V here; on the product it is switched SYS |
| Button | 3 | `wokwi-pushbutton` (`btn1`) to GND | firmware: internal pull-up, active LOW; Wokwi bounce left on (tests debounce) |
| SYS sense | 1 | `wokwi-potentiometer` (`pot1`), 0–3.3 V | stands in for the 100k/100k divider output: VBAT = 2 × pot voltage |
| VIN_DET | 20 (pin `RX`) | `wokwi-slide-switch` (`vin1`): 1 = GND, 3 = 3V3 | HIGH = charger present → weighing locked |
| RING_EN | 21 (pin `TX`) | `wokwi-led` (`ledEn`) + 330 Ω | LED on = ring powered |

**Pot settings** (VBAT = 2 × V_pot, limits from `config.h` §8): V_pot < 1.25 V → NO_SENSE (gating off) ·
1.75–2.20 V → BATTERY (1.80 V needed to leave LOW_BATT) · 1.70–1.75 V → LOW_BATT (ring off) ·
**1.25–1.70 V for 5 s → shutdown** · > 2.20 V → EXT_SUPPLY (gating off). The sim build emulates the
deep sleep: it halts and prints `[SIM] deep sleep emulated`; pressing the button restarts the chip (the C3's
deep-sleep wake is a reset too). Keep the pot near 60 % (≈ 2.0 V) for normal runs.

**Verify in Wokwi** (first run):
1. Pin names `esp:3V3.1`, `esp:GND.1`, `esp:5V.1`, `esp:TX` (GPIO21), `esp:RX` (GPIO20) on the C3 DevKitM board.
2. Serial output: the firmware uses USB CDC (`CDCOnBoot=cdc`, GPIO20/21 are taken by VIN_DET/RING_EN), so the
   Wokwi serial monitor must show the USB Serial/JTAG output. If it shows nothing, that is the cause.
3. `wokwi-potentiometer` attribute `value: "620"` is meant as ≈ 60 % (if the scale is 0–1023). If the scale differs,
   the pot starts at full scale (EXT_SUPPLY) or 0 (NO_SENSE); both are harmless. Turn it to ≈ 60 % by hand.
4. `wokwi-slide-switch` default position must connect pin 2 to pin 1 (GND = not charging). If the log shows
   `[PWR] CHARGING` at boot, swap the `vin1:1` / `vin1:3` connections.
5. `wokwi-hx711` attribute `type` values (`5kg` / `50kg` / `gauge`) and its counts per gram (next section).
6. `set-control` with `control: pressed` on `wokwi-pushbutton` in wokwi-cli scenarios.

## 3. Sim-only firmware changes (`SMARTBOTTLE_SIM`)

One build flag, no sim header and no copy of the sketch. Without the flag every branch is dead code
(`SIM_BUILD = false` in `config.h`), so the hardware build is unchanged.

| What | Hardware build | Sim build | Why |
|---|---|---|---|
| HX711 scale | NVS `cpg`, else 2150 counts/g (assumed) | `SIM_HX711_COUNTS_PER_G` (0.42, **assumed**), NVS scale ignored | The Wokwi HX711 is not a real bridge |
| BLE | radio windows (`ble_protocol.md`) | never started (`BLE_ENABLED = false`) | not simulated |
| Light sleep | on (skipped while USB is open) | off | GPIO/timer light-sleep wake not relied on |
| Low-battery shutdown | deep sleep, button wake | halt, button → `esp_restart()` | same observable behaviour |
| Log | — | `[SIM] ...` banner + raw counts with every valid reading | for the counts/g check |

**Measure the sim counts/g once:** tare (long press) with the HX711 slider at 0, set it to 1000 g, move the IMU
(change accel X to 0.3 and back to 0) to force a new reading, then counts/g = (raw − offset) / 1000 from the
`[SIM] raw` line. Rebuild with `-DSIM_HX711_COUNTS_PER_G=<value>f` added to the build property.

## 4. Build (exact commands)

Run from a short directory (Windows path length), e.g. `%TEMP%`. `<FW>` = full path of this repo's `firmware` folder.

```
cd %TEMP%
"C:\Program Files\Arduino IDE\resources\app\lib\backend\resources\arduino-cli.exe" compile ^
  --fqbn esp32:esp32:esp32c3:CDCOnBoot=cdc --warnings all ^
  --build-property "compiler.cpp.extra_flags=-DSMARTBOTTLE_SIM" ^
  --build-path "%TEMP%\sbb_sim" --output-dir "<FW>\sim\build" "<FW>\src\SmartBottle"
```

This writes `build/SmartBottle.ino.merged.bin` and `build/SmartBottle.ino.elf`, the paths in `wokwi.toml`.
`build/` is generated; do not flash it to real hardware (BLE off, sim scale). The hardware build is the same command
without `--build-property` and `--output-dir`. Add `-DSMARTBOTTLE_HW_REV_C` inside the same property
(space-separated) to see the RING_EN LED switch.

## 5. Run

1. **VS Code + Wokwi extension:** open the `firmware/sim` folder, `F1` → *Wokwi: Start Simulator*. Needs a free
   Wokwi licence activated in the extension (the user does this; one-time).
2. **wokwi-cli (headless, scenarios):** create a CI token at wokwi.com (user account → CI token), then
   ```
   set WOKWI_CLI_TOKEN=<token>
   cd <FW>\sim
   wokwi-cli --timeout 30000 --scenario scenarios/boot_button.yaml .
   wokwi-cli --timeout 30000 --scenario scenarios/long_press_tare.yaml .
   ```
   Exit code 0 = all `wait-serial` steps were seen in time.
3. **wokwi.com in the browser:** new ESP32-C3 project, paste `diagram.json`, then upload the firmware with
   *F1 → Upload Firmware and Start Simulation* (choose `build/SmartBottle.ino.merged.bin`).

## 6. Scenarios

| File | Checks |
|---|---|
| `scenarios/boot_button.yaml` | boot banner, IMU found, first valid reading → `[EVT] baseline set`, short press → `[BTN] short: today 0 / 2000 mL` |
| `scenarios/long_press_tare.yaml` | 2 s press → `[BTN] long: tare requested` → `[LC] tare: offset` → back to IDLE |

**Manual tests (browser / VS Code)**: not scripted because it is unknown whether wokwi-cli can drive the HX711
weight, the slide switch and the potentiometer. Treat these as manual until checked:

| Test | Steps | Expected log |
|---|---|---|
| Sip | baseline at 500 g → set 450 g → move the IMU (accel X 0.3, then 0) | `[EVT] DRINK 50.0 mL` (exact value depends on the counts/g) |
| Refill | 450 g → 700 g → move the IMU | `[EVT] REFILL ...` |
| Drift | change the weight by 5 g, do not move the IMU, wait 60 s | `[EVT] drift ... absorbed` |
| Charging | slide `vin1` to 3V3 → back, do not touch the weight | `[FSM] ... -> CHARGING`, `[THERM] charge`, `COOLDOWN`, `[THERM] cool` every 60 s, at 120 s `cool-down done ... (weight stable)` |
| Low battery | pot to ≈ 1.6 V for > 5 s | `[PWR] VBAT below shutdown limit`, `[SIM] deep sleep emulated`; button restarts |
