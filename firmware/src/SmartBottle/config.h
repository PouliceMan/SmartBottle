/**
 * @file config.h
 * @brief SmartBottle pin map and every tunable constant in one place.
 *
 * Pin map: electronics/schematics.md section 1, rev C (2026-10-17). Firmware does not pick pins.
 * Thresholds: docs/mathematical_models.md (rest gates, classifier) and docs/interfaces.md section 3
 * (ring current cap, battery limits). Values tagged "assumed" are starting values for the Stage 2 bench.
 */
#pragma once
#include <Arduino.h>

// ============================================================================
// 0. BUILD TARGET. SMARTBOTTLE_SIM is set only for the Wokwi build (firmware/sim/README.md):
//    arduino-cli compile ... --build-property "compiler.cpp.extra_flags=-DSMARTBOTTLE_SIM"
//    Without it every SIM_BUILD branch is dead code and the hardware build is unchanged.
// ============================================================================
#ifdef SMARTBOTTLE_SIM
constexpr bool SIM_BUILD = true;
#else
constexpr bool SIM_BUILD = false;
#endif
// Wokwi HX711 counts per gram. ASSUMED for the "5kg" part type; measure it in the sim (README) and override
// with -DSIM_HX711_COUNTS_PER_G=<value> in the same build property.
#ifndef SIM_HX711_COUNTS_PER_G
#define SIM_HX711_COUNTS_PER_G 0.42f
#endif

// ============================================================================
// 1. PIN MAP (ESP32-C3 SuperMini, rev C). GPIO2/8/9 = strapping pins, left unconnected.
// ============================================================================
constexpr uint8_t PIN_IMU_INT     = 0;   // MPU-6050 INT, push-pull, active HIGH (motion wake)
constexpr uint8_t PIN_VBAT_SENSE  = 1;   // SYS -> 100k -> GPIO1 -> 100k -> GND (ADC1_CH1); valid only while VIN_DET LOW
constexpr uint8_t PIN_BUTTON      = 3;   // Tare/progress button to GND, internal pull-up, active LOW
constexpr uint8_t PIN_I2C_SDA     = 4;   // MPU-6050 SDA
constexpr uint8_t PIN_I2C_SCL     = 5;   // MPU-6050 SCL
constexpr uint8_t PIN_RING_DIN    = 6;   // WS2812B DIN via 330 ohm, ring powered from SYS (via RING_EN switch)
constexpr uint8_t PIN_HX711_DOUT  = 7;   // HX711 DOUT
constexpr uint8_t PIN_HX711_SCK   = 10;  // HX711 PD_SCK (moved from GPIO8 in rev B)
// Rev C. GPIO20/21 are UART0 RX/TX: never call Serial0.begin() (Serial is the USB CDC with CDCOnBoot=cdc).
constexpr uint8_t PIN_VIN_DET     = 20;  // HIGH = Qi or USB-C present (divider from TP4056 IN+), no internal pull
constexpr uint8_t PIN_RING_EN     = 21;  // HIGH = ring powered (N-FET -> P-FET high-side switch, 10k gate pull-down)

// Build options for boards that lack a rev C part. VIN_DET is required for the charging lock (O24/O28).
constexpr bool    VIN_DET_FITTED     = true;  // false: bench board without the divider -> never "charging"
constexpr bool    RING_SWITCH_FITTED = true;  // runtime target B (decided 2026-10-19): ring off when not displaying
constexpr uint32_t RING_POWERUP_MS   = 2;     // VDD settle before the first frame (10 uF after Q2; assumed)

// ============================================================================
// 2. I2C / IMU (MPU-6050 at 0x68, +-2 g range -> 16384 LSB/g, datasheet)
// ============================================================================
constexpr uint32_t I2C_CLOCK_HZ          = 400000;
constexpr uint16_t I2C_TIMEOUT_MS        = 50;    // architecture_fsm.md 3.8
constexpr uint8_t  I2C_MAX_ERRORS        = 3;     // consecutive failed reads before 9-clock bus recovery
constexpr uint32_t IMU_RECOVERY_INTERVAL_MS = 5000; // at most one recovery attempt per 5 s
constexpr uint8_t  IMU_ADDR              = 0x68;
constexpr float    IMU_LSB_PER_G         = 16384.0f;
constexpr uint32_t IMU_SAMPLE_PERIOD_MS  = 50;    // 20 Hz (mathematical_models.md 2.2)
constexpr uint8_t  IMU_WINDOW_N          = 30;    // sigma_a window: 30 samples at 20 Hz = 1.5 s
// Mounting: which IMU axis points "up" along the load-cell axis. OPEN (interfaces.md 4) -> assumed +Z.
constexpr uint8_t  IMU_UP_AXIS           = 2;     // 0 = X, 1 = Y, 2 = Z
constexpr int8_t   IMU_UP_SIGN           = +1;
// Accelerometer zero offsets in g, from bench_mpu6050 'z' command. 0 until measured (assumed).
constexpr float    IMU_OFFSET_G[3]       = {0.0f, 0.0f, 0.0f};
// Motion interrupt (MPU-6050 MOT_THR 2 mg/LSB, MOT_DUR 1 ms/LSB per register map). Assumed, tune on bench.
constexpr uint8_t  IMU_MOT_THRESHOLD     = 10;    // ~20 mg
constexpr uint8_t  IMU_MOT_DURATION      = 5;     // ~5 ms

// ============================================================================
// 3. REST GATES (mathematical_models.md 2.2) - starting values, assumed, tuned in TC-S02
// ============================================================================
constexpr float    GRAVITY_MS2           = 9.80665f;
constexpr float    ACCEL_MAG_TOL_G       = 0.04f;  // | |a| - 1 g | < 0.04 g
constexpr float    TILT_MAX_DEG          = 3.0f;   // reject above
constexpr float    TILT_COMP_MIN_DEG     = 0.5f;   // cosine compensation between 0.5 and 3.0 deg
constexpr float    IMU_SIGMA_MAX_MS2     = 0.05f;  // rolling sigma of |a| over IMU_WINDOW_N
constexpr uint32_t REST_HOLD_MS          = 1500;   // IMU gate must hold this long
constexpr float    LC_SIGMA_MAX_G        = 0.30f;  // load-cell (slosh) gate
constexpr uint8_t  LC_SIGMA_N            = 5;      // sigma over the last 5 HX711 readings
constexpr uint8_t  LC_MEDIAN_N           = 10;     // reported weight = median of the last 10 readings

// ============================================================================
// 4. LOAD CELL (HX711, gain 128, RATE pin = 10 SPS on the module)
// ============================================================================
// Default scale if NVS is empty: 1 mV/V (listing) at ~3.3 V excitation -> ~3.3 uV/g; HX711 gain 128 maps
// +-0.5*AVDD/128 = +-12.9 mV onto +-2^23 counts -> ~651 counts/uV -> ~2150 counts/g. ASSUMED; sign unknown.
// Replace with the bench_hx711 calibration (it writes NVS directly). The sim build ignores the NVS scale.
constexpr float    LC_DEFAULT_COUNTS_PER_G = SIM_BUILD ? SIM_HX711_COUNTS_PER_G : 2150.0f;
constexpr char     NVS_NAMESPACE[]       = "smartbottle";  // shared with bench_hx711 - keep identical
constexpr char     NVS_KEY_SCALE[]       = "cpg";          // float, counts per gram
constexpr char     NVS_KEY_OFFSET[]      = "offset";       // int32, raw counts at zero (tare)
constexpr uint32_t TARE_TIMEOUT_MS       = 10000;  // give up if the base is not at rest within this time

// ============================================================================
// 5. INTAKE CLASSIFIER (mathematical_models.md 3); water: 1 g = 1 mL
// ============================================================================
constexpr float    DRINK_MIN_ML          = 15.0f;
constexpr float    REFILL_MAX_ML         = -30.0f;  // delta <= -30 mL = refill
constexpr float    TUMBLER_ABSENT_G      = -100.0f; // net reading below this = tumbler unclamped (assumed)
constexpr uint32_t REMINDER_MS           = 45UL * 60UL * 1000UL;   // 45 min without a drink
constexpr uint32_t SETTLE_TIMEOUT_MS     = 60000;  // give up waiting for rest (e.g. carried in a bag)
constexpr uint32_t DRIFT_CHECK_MS        = 60000;  // periodic re-read while idle (drift tracking)

// ============================================================================
// 5b. DAILY GOAL + DAY BOUNDARY (decisions O26/O27, 2026-10-19)
// ============================================================================
constexpr uint16_t DAILY_GOAL_DEFAULT_ML = 2000;    // decided default; app may change it over BLE
constexpr uint16_t DAILY_GOAL_MIN_ML     = 250;     // writes outside [min, max] are rejected (sanity range)
constexpr uint16_t DAILY_GOAL_MAX_ML     = 6000;
constexpr int16_t  TZ_DEFAULT_MIN        = 540;     // UTC+9 (Korea) until the app sends an offset
constexpr int16_t  TZ_MIN_MIN            = -720;    // UTC-12
constexpr int16_t  TZ_MAX_MIN            = 840;     // UTC+14
constexpr uint32_t EPOCH_VALID_MIN       = 1700000000UL; // 2023-11-14: below this the clock was never set
constexpr uint32_t DAY_LENGTH_MS         = 24UL * 3600UL * 1000UL; // fallback without time sync: 24 h after boot
constexpr char     NVS_KEY_GOAL[]        = "goal";  // uint16, mL
constexpr char     NVS_KEY_TZ[]          = "tz";    // int16, minutes east of UTC

// ============================================================================
// 5c. BLE (firmware/ble_protocol.md). Custom 128-bit UUIDs, base 96b2xxxx-8bd5-4438-9a3d-ed0b961c7ccd
// ============================================================================
constexpr char     BLE_DEVICE_NAME[]     = "SmartBottle";
constexpr char     BLE_UUID_SERVICE[]    = "96b20001-8bd5-4438-9a3d-ed0b961c7ccd";
constexpr char     BLE_UUID_INTAKE[]     = "96b20002-8bd5-4438-9a3d-ed0b961c7ccd"; // read/notify, uint16 mL today
constexpr char     BLE_UUID_GOAL[]       = "96b20003-8bd5-4438-9a3d-ed0b961c7ccd"; // read/write, uint16 mL
constexpr char     BLE_UUID_TIME[]       = "96b20004-8bd5-4438-9a3d-ed0b961c7ccd"; // read/write, uint32 epoch + int16 tz
constexpr bool     BLE_ENABLED           = !SIM_BUILD; // Wokwi does not simulate the BLE radio
// The radio is on only in windows (no automatic light sleep in the core: CONFIG_PM_ENABLE is not set).
constexpr uint32_t BLE_WINDOW_MS         = 120000;  // after boot and after each short press, on battery
constexpr uint32_t BLE_MAX_CONNECTED_MS  = 300000;  // on battery: drop a connected app after 5 min
constexpr uint32_t BLE_LINGER_MS         = 120000;  // keep advertising this long after the charger is removed
constexpr uint32_t BLE_RETRY_MS          = 10000;   // back-off after a failed stack init

// ============================================================================
// 6. BUTTON (schematics.md 3.5: bounce typically < 10 ms, assumed)
// ============================================================================
constexpr uint32_t BUTTON_DEBOUNCE_MS    = 30;
constexpr uint32_t BUTTON_LONG_MS        = 1500;   // long press = tare
constexpr uint32_t PROGRESS_SHOW_MS      = 3000;   // short press = progress on the ring

// ============================================================================
// 7. LED RING (interfaces.md 3, schematics.md 2.3)
// ============================================================================
constexpr uint8_t  RING_NUM_LEDS         = 24;
constexpr uint8_t  RING_MAX_BRIGHTNESS   = 64;     // global cap, out of 255
constexpr uint16_t RING_MAX_CURRENT_MA   = 150;    // hard cap, total ring current
constexpr float    RING_MA_PER_CHANNEL   = 20.0f;  // per colour channel at 255 (rule of thumb, assumed)
constexpr uint32_t RING_FRAME_MS         = 20;     // 50 Hz animation frames
constexpr uint32_t FLASH_DRINK_MS        = 600;
constexpr uint32_t FLASH_REFILL_MS       = 800;
constexpr uint32_t FLASH_TARE_MS         = 300;
constexpr uint32_t REMINDER_SHOW_MS      = 4000;   // amber breathing

// ============================================================================
// 8. POWER (interfaces.md 3, schematics.md 2-3)
// ============================================================================
constexpr float    VBAT_DIVIDER_RATIO    = 2.0f;   // 100k / 100k
constexpr uint32_t VBAT_CHECK_MS         = 1000;
constexpr uint16_t VBAT_SENSE_MIN_MV     = 2500;   // below: divider not connected (bench) -> no power gating
constexpr uint16_t VBAT_EXTERNAL_MV      = 4400;   // above any LiPo voltage -> USB bench supply on the 5V pin
constexpr uint8_t  VIN_DET_EXIT_COUNT    = 2;      // consecutive LOW checks before "charger removed" (Qi drop-outs)
constexpr uint16_t VBAT_RING_OFF_MV      = 3500;   // WS2812B min VDD 3.5 V (datasheet)
constexpr uint16_t VBAT_RING_ON_MV       = 3600;   // hysteresis
constexpr uint16_t VBAT_SHUTDOWN_MV      = 3400;   // under load
constexpr uint8_t  VBAT_SHUTDOWN_COUNT   = 5;      // consecutive checks below -> shutdown
constexpr uint32_t CHARGE_COOLDOWN_MS    = 120000; // 2 min thermal settle before a new baseline

// ============================================================================
// 9. SLEEP
// ============================================================================
// Skipped automatically while the USB serial is connected. Off in the sim (Wokwi light-sleep wake not relied on).
constexpr bool     LIGHT_SLEEP_ENABLED   = !SIM_BUILD;
constexpr uint32_t IDLE_TICK_MS          = 1000;   // light-sleep timer wake while idle
