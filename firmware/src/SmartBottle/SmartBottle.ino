/**
 * @file SmartBottle.ino
 * @brief SmartBottle hydration-monitor base - main firmware (ESP32-C3 SuperMini, Arduino core 3.x).
 *
 * FSM and timing: firmware/architecture_fsm.md. Math: docs/mathematical_models.md. Pins: config.h (rev C).
 * BLE protocol: firmware/ble_protocol.md.
 * Build: arduino-cli compile --fqbn esp32:esp32:esp32c3:CDCOnBoot=cdc firmware/src/SmartBottle
 *
 * Modules: config.h (pins + constants), load_cell.* (HX711 + NVS), imu.* (MPU-6050 rest gate),
 *          led_ring.* (WS2812B with power cap + RING_EN switch), button.h (debounce),
 *          power.* (VBAT, VIN_DET charging, sleep), ble_link.* (GATT: intake, goal, time), day_clock.h (midnight).
 */
#include <Arduino.h>
#include "config.h"
#include "load_cell.h"
#include "imu.h"
#include "led_ring.h"
#include "button.h"
#include "power.h"
#include "ble_link.h"
#include "day_clock.h"
#include <Preferences.h>
#include <sys/time.h>

// ============================================================================
// FSM
// ============================================================================
enum class State { SETTLING, IDLE, CHARGING, COOLDOWN };
static const char* stateName(State s) {
  switch (s) {
    case State::SETTLING: return "SETTLING";
    case State::IDLE:     return "IDLE";
    case State::CHARGING: return "CHARGING";
    case State::COOLDOWN: return "COOLDOWN";
  }
  return "?";
}

static LoadCell lc;
static Imu imu;
static LedRing ring;
static Button button;
static Power power;
static BleLink ble;

static State state = State::SETTLING;
static uint32_t stateMs = 0;          // time of entering the current state

// Weighing / classifier registers
static bool hasBaseline = false;      // O15 fix: first valid reading after boot/charge becomes the baseline
static float baselineG = 0.0f;
static bool motionPending = false;    // motion seen since the last valid reading
static bool restActive = false;       // IMU gate currently true
static uint32_t restStartMs = 0;
static uint32_t lastValidMs = 0;
static uint32_t lastIdleTickMs = 0;

// Tare request (long press)
static bool tarePending = false;
static uint32_t tareStartMs = 0;

// Daily progress + reminder
static float dailyMl = 0.0f;
static uint16_t goalMl = DAILY_GOAL_DEFAULT_ML;   // O26: NVS-backed, writable over BLE
static int16_t tzMin = TZ_DEFAULT_MIN;            // O27: minutes east of UTC, NVS-backed
static DayClock::Tracker dayTracker;
static uint32_t reminderRefMs = 0;    // last drink or last reminder

// ============================================================================
static void enterState(State s) {
  if (s == state) return;
  Serial.printf("[FSM] %s -> %s\n", stateName(state), stateName(s));
  state = s;
  stateMs = millis();
  if (s == State::SETTLING) {
    // Fresh windows: only samples taken in this settling period may feed the gates and the median.
    imu.clearWindow();
    lc.clearWindow();
    restActive = false;
  }
}

static float goalFraction() { return dailyMl / goalMl; }
static uint16_t dailyMlU16() { return (uint16_t)constrain(lroundf(dailyMl), 0L, 65535L); }

// Wall clock (O27): valid once the app has written a plausible epoch. The system time keeps running through
// light and deep sleep (RTC timer), so it stays valid after the low-battery shutdown wake as well.
static uint32_t epochNow() { return (uint32_t)time(nullptr); }
static bool clockValid() { return epochNow() >= EPOCH_VALID_MIN; }

static void loadSettings() {
  Preferences nvs;
  nvs.begin(NVS_NAMESPACE, true);
  const uint16_t g = nvs.getUShort(NVS_KEY_GOAL, DAILY_GOAL_DEFAULT_ML);
  const int16_t tz = nvs.getShort(NVS_KEY_TZ, TZ_DEFAULT_MIN);
  nvs.end();
  goalMl = (g >= DAILY_GOAL_MIN_ML && g <= DAILY_GOAL_MAX_ML) ? g : DAILY_GOAL_DEFAULT_ML;
  tzMin = (tz >= TZ_MIN_MIN && tz <= TZ_MAX_MIN) ? tz : TZ_DEFAULT_MIN;
  Serial.printf("[SYS] goal %u mL, tz %+d min, clock %s\n", goalMl, tzMin, clockValid() ? "valid" : "not set");
}

// Classifier (mathematical_models.md 3). Reading is net grams (tare removed); water 1 g = 1 mL.
static void evaluateReading(float g, uint32_t now) {
  const float tilt = imu.tiltDeg();
  if (tilt >= TILT_COMP_MIN_DEG) g /= cosf(tilt * DEG_TO_RAD);  // cosine tilt compensation (2.3)
  Serial.printf("[LC] valid reading %.1f g (sigma %.2f g, tilt %.2f deg, |a| %.3f g)\n",
                g, lc.sigmaGrams(), tilt, imu.magG());
  if (SIM_BUILD) Serial.printf("[SIM] raw %ld counts, offset %ld (for the counts/g check)\n", (long)lc.lastRaw(),
                               (long)lc.offset());

  if (g < TUMBLER_ABSENT_G) {
    Serial.println(F("[EVT] tumbler absent -> baseline cleared"));
    hasBaseline = false;
  } else if (!hasBaseline) {
    baselineG = g;
    hasBaseline = true;
    Serial.printf("[EVT] baseline set: %.1f g (no event)\n", g);
  } else {
    const float delta = baselineG - g;  // dV = V_pre - V_post
    if (delta >= DRINK_MIN_ML) {
      dailyMl += delta;
      baselineG = g;
      reminderRefMs = now;
      ring.flash(Colors::GREEN, FLASH_DRINK_MS);
      ble.setIntake(dailyMlU16());
      Serial.printf("[EVT] DRINK %.1f mL  (today %.0f / %u mL)\n", delta, dailyMl, goalMl);
    } else if (delta <= REFILL_MAX_ML) {
      baselineG = g;
      ring.flash(Colors::CYAN, FLASH_REFILL_MS);
      Serial.printf("[EVT] REFILL %.1f mL -> new baseline %.1f g\n", -delta, g);
    } else if (!motionPending) {
      baselineG = g;  // no motion since last reading: slow drift / condensation -> track it
      Serial.printf("[EVT] drift %.1f g absorbed\n", -delta);
    } else {
      Serial.printf("[EVT] disturbance %.1f g discarded\n", -delta);
    }
  }
  motionPending = false;
  lastValidMs = now;
}

static void doTare(uint32_t now) {
  if (lc.tareFromWindow()) {
    baselineG = 0.0f;  // by definition the reading is now 0 g
    hasBaseline = true;
    motionPending = false;
    lastValidMs = now;
    ring.flash(Colors::WHITE, FLASH_TARE_MS);
  }
  tarePending = false;
}

static void handleButton(uint32_t now) {
  switch (button.update()) {
    case Button::Event::SHORT:
      Serial.printf("[BTN] short: today %.0f / %u mL (%.0f %%), BLE window open\n", dailyMl, goalMl,
                    100.0f * goalFraction());
      ring.progress(goalFraction(), PROGRESS_SHOW_MS);
      ble.openWindow(now);  // the app can sync time / goal for the next BLE_WINDOW_MS
      break;
    case Button::Event::LONG:
      if (state == State::CHARGING || state == State::COOLDOWN) {
        Serial.println(F("[BTN] long: tare refused while charging / cooling down"));
        ring.flash(Colors::RED, FLASH_TARE_MS);
      } else {
        Serial.println(F("[BTN] long: tare requested - keep the base still"));
        tarePending = true;
        tareStartMs = now;
        if (state != State::SETTLING) enterState(State::SETTLING);
        else stateMs = now;  // restart the settle timeout
      }
      break;
    case Button::Event::NONE:
      break;
  }
}

static void handlePower(uint32_t now) {
  if (power.update()) {
    Serial.printf("[PWR] %s, VBAT %u mV\n", Power::name(power.state()), power.vbatMv());
  }
  ring.setEnabled(power.ringAllowed());
  if (power.shutdownDue()) {
    ring.off();
    lc.powerDown();
    imu.sleep();
    Power::shutdown();
  }
  if (power.charging() && state != State::CHARGING) {
    // O24/O28: weighing locked while VIN_DET is HIGH (thermal drift), but the pre-charge baseline is KEPT,
    // so a drink taken just before (or while) charging is counted after the cool-down. The base was most
    // likely handled to put it on the pad, so the post-charge reading counts as "after motion".
    tarePending = false;
    motionPending = true;
    if (state != State::COOLDOWN) {
      if (hasBaseline) Serial.printf("[PWR] charging: pre-charge baseline %.1f g kept\n", baselineG);
      else Serial.println(F("[PWR] charging: no baseline yet (first reading after cool-down sets it)"));
    }
    enterState(State::CHARGING);
  } else if (!power.charging() && state == State::CHARGING) {
    enterState(State::COOLDOWN);
  }
  (void)now;
}

// Applies values the app wrote over BLE (posted by the NimBLE task, consumed here in the loop task).
static void handleBle(uint32_t now) {
  ble.update(now, power.charging());

  uint16_t g;
  if (ble.takeGoal(g)) {
    if (g >= DAILY_GOAL_MIN_ML && g <= DAILY_GOAL_MAX_ML) {
      goalMl = g;
      Preferences nvs;
      nvs.begin(NVS_NAMESPACE, false);
      nvs.putUShort(NVS_KEY_GOAL, goalMl);
      nvs.end();
      Serial.printf("[BLE] goal set to %u mL (saved)\n", goalMl);
    } else {
      Serial.printf("[BLE] goal %u mL rejected (allowed %u-%u)\n", g, DAILY_GOAL_MIN_ML, DAILY_GOAL_MAX_ML);
    }
    ble.setGoal(goalMl);  // publish the value in force (restores it after a rejected write)
  }

  BleLink::TimeSync t;
  if (ble.takeTime(t)) {
    if (t.hasTz && t.tzMin >= TZ_MIN_MIN && t.tzMin <= TZ_MAX_MIN && t.tzMin != tzMin) {
      tzMin = t.tzMin;
      Preferences nvs;
      nvs.begin(NVS_NAMESPACE, false);
      nvs.putShort(NVS_KEY_TZ, tzMin);
      nvs.end();
      dayTracker.unlatch();  // re-latch today in the new zone without resetting the total
    }
    if (t.epochS >= EPOCH_VALID_MIN) {
      const bool wasValid = clockValid();
      timeval tv = {(time_t)t.epochS, 0};
      settimeofday(&tv, nullptr);
      Serial.printf("[BLE] time set: epoch %lu, tz %+d min%s\n", (unsigned long)t.epochS, tzMin,
                    wasValid ? "" : " -> midnight reset active (24 h fallback off)");
    } else {
      Serial.printf("[BLE] time %lu rejected (before 2023-11)\n", (unsigned long)t.epochS);
    }
    ble.setTime(clockValid() ? epochNow() : 0, tzMin);
  }
}

static void resetDay(const __FlashStringHelper* why) {
  dailyMl = 0.0f;
  ble.setIntake(0);
  Serial.print(F("[DAY] new day ("));
  Serial.print(why);
  Serial.println(F("): daily total reset"));
}

static void handleSchedule(uint32_t now) {
  // O27: local midnight once the app has set the clock; until then every 24 h after boot.
  // The first clock check after a sync only latches today, so a mid-day sync keeps the total.
  if (clockValid()) {
    if (dayTracker.checkClock(epochNow(), tzMin)) resetDay(F("local midnight"));
  } else if (dayTracker.checkUptime(now, DAY_LENGTH_MS)) {
    resetDay(F("24 h after boot, clock not set"));
  }
  if (state != State::CHARGING && now - reminderRefMs >= REMINDER_MS) {
    reminderRefMs = now;
    ring.breathe(Colors::AMBER, REMINDER_SHOW_MS);
    Serial.println(F("[REMINDER] 45 min without a drink"));
  }
}

static void runSettling(uint32_t now) {
  lc.update();
  if (imu.update()) {
    if (!imu.magOk() || !imu.tiltOk()) motionPending = true;
    if (imu.restGate()) {
      if (!restActive) { restActive = true; restStartMs = now; }
    } else {
      restActive = false;
      lc.clearWindow();  // samples taken while moving must not reach the median
    }
  }

  // Valid = IMU gate held >= 1.5 s AND load-cell sigma gate (mathematical_models.md 2.2)
  if (restActive && now - restStartMs >= REST_HOLD_MS && lc.windowFull() && lc.sloshGateOk()) {
    if (tarePending) doTare(now);
    else evaluateReading(lc.medianGrams(), now);
    imu.consumeMotionInterrupt();  // drop the latch set by the lift/set-down we just processed
    enterState(State::IDLE);
    return;
  }

  if (tarePending && now - tareStartMs >= TARE_TIMEOUT_MS) {
    Serial.println(F("[BTN] tare failed: base not at rest within the timeout"));
    ring.flash(Colors::RED, FLASH_TARE_MS);
    tarePending = false;
  }
  if (!tarePending && now - stateMs >= SETTLE_TIMEOUT_MS) {
    Serial.println(F("[FSM] no rest within timeout (still moving?) - retry later"));
    lastValidMs = now;  // next periodic retry in DRIFT_CHECK_MS; motionPending stays set
    enterState(State::IDLE);
  }
}

static void runIdle(uint32_t now) {
  // INT is latched HIGH on motion; only touch the I2C bus when the pin says so.
  if (digitalRead(PIN_IMU_INT) == HIGH && imu.consumeMotionInterrupt()) {
    motionPending = true;
    enterState(State::SETTLING);
    return;
  }
  if (now - lastIdleTickMs >= IDLE_TICK_MS) {
    // Software motion check as a backup for the INT line (e.g. not wired on the bench).
    lastIdleTickMs = now;
    if (imu.sampleNow() && (!imu.magOk() || !imu.tiltOk())) {
      motionPending = true;
      enterState(State::SETTLING);
      return;
    }
  }
  if (now - lastValidMs >= DRIFT_CHECK_MS) {
    enterState(State::SETTLING);  // periodic re-read: drift tracking, straw sips, refills without lifting
    return;
  }

  // Light sleep only when nothing is animating or pending and the radio is off. INT latch was just cleared above.
  if (ring.idle() && !button.busy() && !ble.active()) {
    const uint32_t toTick = IDLE_TICK_MS - min<uint32_t>(IDLE_TICK_MS, now - lastIdleTickMs);
    const uint32_t toDrift = DRIFT_CHECK_MS - min<uint32_t>(DRIFT_CHECK_MS, now - lastValidMs);
    Power::lightSleep(min(toTick, toDrift));
  }
}

// ============================================================================
void setup() {
  Serial.begin(115200);
  const uint32_t t0 = millis();
  while (!Serial && millis() - t0 < 1500) {}  // give the USB CDC host a moment (boot only)
  Serial.println(F("\n[SYS] SmartBottle firmware (rev C pin map)"));
  if (SIM_BUILD) Serial.println(F("[SIM] Wokwi build: BLE off, light sleep off, HX711 sim scale, deep sleep emulated"));

  button.begin();
  ring.begin();
  power.begin();
  lc.begin();
  imu.begin();
  loadSettings();
  if (!lc.isCalibrated()) Serial.println(F("[SYS] WARNING: load cell not calibrated - run bench_hx711"));

  const uint32_t now = millis();
  reminderRefMs = lastValidMs = lastIdleTickMs = stateMs = now;
  dayTracker.startUptime(now);
  ble.setGoal(goalMl);
  ble.setTime(clockValid() ? epochNow() : 0, tzMin);
  ble.openWindow(now);  // boot window: lets the app set the clock right after power-on
  state = State::SETTLING;  // boot: first valid reading becomes the baseline (no event)
}

void loop() {
  const uint32_t now = millis();
  handlePower(now);
  handleButton(now);
  handleBle(now);
  handleSchedule(now);

  switch (state) {
    case State::SETTLING: runSettling(now); break;
    case State::IDLE:     runIdle(now);     break;
    case State::CHARGING: break;            // weighing locked, ring power-gated
    case State::COOLDOWN:
      if (now - stateMs >= CHARGE_COOLDOWN_MS) {
        // O24/O28: baseline NOT cleared. The first valid reading after the 120 s thermal settle is classified
        // against the pre-charge baseline, so a drink taken around the charge is still counted.
        Serial.println(F("[FSM] cool-down done: next reading compared with the pre-charge baseline"));
        enterState(State::SETTLING);
      }
      break;
  }
  ring.update();
}
