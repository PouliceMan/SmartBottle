/**
 * @file power.h
 * @brief Battery sense, external-power detection (VIN_DET), ring power gating, light sleep, low-battery shutdown.
 *
 * "Charging" means VIN_DET is HIGH (rev Z: USB-C on the TP4056; rev C: Qi or USB-C). VBAT is read only while
 * VIN_DET is LOW: on rev C the GPIO1 divider then sees SYS fed from IN+ through D2; on rev Z (no power path,
 * SYS = VBAT) it sees the cell terminal under charge, which is not a rest voltage either (schematics.md 3.1).
 */
#pragma once
#include <Arduino.h>
#include "config.h"

enum class PowerState {
  NO_SENSE,   // divider reads < 2.5 V: not connected (bench) -> no gating
  EXT_SUPPLY, // > 4.4 V with VIN_DET LOW: bench USB supply on the 5V pin -> no gating
  BATTERY,    // normal
  CHARGING,   // VIN_DET HIGH: weighing locked, ring off (rev C: V_IH not met at SYS 4.4-4.7 V;
              // rev Z: charging-load rule, O43)
  LOW_BATT,   // < 3.5 V: ring off
};

class Power {
 public:
  void begin();
  bool update();                       // every VBAT_CHECK_MS; true when the state changed
  PowerState state() const { return state_; }
  uint16_t vbatMv() const { return vbatMv_; }   // last reading taken on battery (held while charging)
  bool charging() const { return state_ == PowerState::CHARGING; }
  bool ringAllowed() const { return state_ != PowerState::CHARGING && state_ != PowerState::LOW_BATT; }
  bool shutdownDue() const { return lowCount_ >= VBAT_SHUTDOWN_COUNT; }
  static bool vinPresent();            // raw VIN_DET level (false when not fitted)
  static const char* name(PowerState s);

  // Light sleep until the timer, the IMU INT (GPIO0 HIGH) or the button (GPIO3 LOW) wakes us.
  // Returns false (no sleep) while the USB serial host is connected, so bench logging keeps working.
  static bool lightSleep(uint32_t maxMs);
  // Deep sleep with button wake. RAM is lost; only NVS (scale, tare offset, goal, tz) survives.
  [[noreturn]] static void shutdown();

 private:
  uint16_t readVbatMv();
  PowerState state_ = PowerState::BATTERY;
  uint16_t vbatMv_ = 0;
  uint32_t lastCheckMs_ = 0;
  uint8_t lowCount_ = 0;
  uint8_t vinLowCount_ = 0;
};
