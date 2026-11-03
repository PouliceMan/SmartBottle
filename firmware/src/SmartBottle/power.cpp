#include "power.h"
#include <esp_sleep.h>
#include <driver/gpio.h>

void Power::begin() {
  analogReadResolution(12);
  analogSetPinAttenuation(PIN_VBAT_SENSE, ADC_11db);  // ~0-2.5 V usable; VBAT/2 <= 2.1 V
  // External divider defines the level; an internal pull-down (~45k) would pull 4.4 V in below V_IH.
  if (VIN_DET_FITTED) pinMode(PIN_VIN_DET, INPUT);
  lastCheckMs_ = millis() - VBAT_CHECK_MS;  // force a check on the first update()
}

uint16_t Power::readVbatMv() {
  // analogReadMilliVolts() applies the factory eFuse ADC calibration. Average 8 to cut ADC noise.
  uint32_t sum = 0;
  for (uint8_t i = 0; i < 8; i++) sum += analogReadMilliVolts(PIN_VBAT_SENSE);
  return (uint16_t)((sum / 8.0f) * VBAT_DIVIDER_RATIO);
}

bool Power::vinPresent() {
  return VIN_DET_FITTED && digitalRead(PIN_VIN_DET) == HIGH;
}

bool Power::update() {
  const uint32_t now = millis();
  if (now - lastCheckMs_ < VBAT_CHECK_MS) return false;
  lastCheckMs_ = now;
  const PowerState prev = state_;

  // Plug-in locks weighing at once; removal needs VIN_DET_EXIT_COUNT LOW checks so a Qi coupling
  // drop-out (bottle nudged on the pad) does not start a cool-down.
  const bool vin = vinPresent();
  vinLowCount_ = vin ? 0 : (uint8_t)min<uint16_t>(vinLowCount_ + 1, 255);
  if (vin || (prev == PowerState::CHARGING && vinLowCount_ < VIN_DET_EXIT_COUNT)) {
    state_ = PowerState::CHARGING;  // SYS != VBAT now: keep the last battery reading, no low-battery count
    lowCount_ = 0;
    return state_ != prev;
  }

  const uint16_t v = readVbatMv();
  vbatMv_ = v;
  if (v < VBAT_SENSE_MIN_MV) {
    state_ = PowerState::NO_SENSE;
  } else if (v > VBAT_EXTERNAL_MV) {
    state_ = PowerState::EXT_SUPPLY;
  } else if (v < VBAT_RING_OFF_MV || (prev == PowerState::LOW_BATT && v < VBAT_RING_ON_MV)) {
    state_ = PowerState::LOW_BATT;
  } else {
    state_ = PowerState::BATTERY;
  }

  const bool onBattery = (state_ == PowerState::BATTERY || state_ == PowerState::LOW_BATT);
  lowCount_ = (onBattery && v < VBAT_SHUTDOWN_MV) ? (uint8_t)(lowCount_ + 1) : 0;
  return state_ != prev;
}

const char* Power::name(PowerState s) {
  switch (s) {
    case PowerState::NO_SENSE: return "NO_SENSE";
    case PowerState::EXT_SUPPLY: return "EXT_SUPPLY";
    case PowerState::BATTERY:  return "BATTERY";
    case PowerState::CHARGING: return "CHARGING";
    case PowerState::LOW_BATT: return "LOW_BATT";
  }
  return "?";
}

bool Power::lightSleep(uint32_t maxMs) {
  if (!LIGHT_SLEEP_ENABLED || maxMs < 20) return false;
#if ARDUINO_USB_CDC_ON_BOOT
  // The USB-Serial-JTAG link drops during light sleep; stay awake while a host has the port open.
  if (Serial.isConnected()) return false;
#endif
  Serial.flush();
  gpio_wakeup_enable((gpio_num_t)PIN_IMU_INT, GPIO_INTR_HIGH_LEVEL);
  gpio_wakeup_enable((gpio_num_t)PIN_BUTTON, GPIO_INTR_LOW_LEVEL);
  esp_sleep_enable_gpio_wakeup();
  esp_sleep_enable_timer_wakeup((uint64_t)maxMs * 1000ULL);
  esp_light_sleep_start();  // millis() keeps counting: esp_timer is corrected from the RTC on wake
  gpio_wakeup_disable((gpio_num_t)PIN_IMU_INT);
  gpio_wakeup_disable((gpio_num_t)PIN_BUTTON);
  return true;
}

void Power::shutdown() {
  Serial.println(F("[PWR] VBAT below shutdown limit -> deep sleep (button wakes)"));
  Serial.flush();
  if (SIM_BUILD) {
    // Wokwi: the deep-sleep GPIO wake is not relied on. A C3 deep-sleep wake is a reset, so emulate exactly that:
    // stay halted (terminal state, outside the FSM) until the button is pressed, then restart.
    Serial.println(F("[SIM] deep sleep emulated: press the button to wake (= reset)"));
    while (digitalRead(PIN_BUTTON) == HIGH) delay(10);
    esp_restart();
  }
  esp_deep_sleep_enable_gpio_wakeup(1ULL << PIN_BUTTON, ESP_GPIO_WAKEUP_GPIO_LOW);
  esp_deep_sleep_start();
}
