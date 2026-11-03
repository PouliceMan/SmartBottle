/**
 * @file ble_link.h
 * @brief BLE GATT link to the phone app (NimBLE via the core's BLE library): intake readout, daily goal,
 *        time sync. Protocol and UUIDs: firmware/ble_protocol.md.
 *
 * Radio policy: the core has no automatic light sleep (CONFIG_PM_ENABLE unset), and a manual light sleep
 * would break an open link, so the radio runs only in windows and the stack is fully de-initialised between
 * them (idle current unchanged from the no-BLE build):
 *   - while on external power (VIN_DET HIGH), plus BLE_LINGER_MS after unplugging;
 *   - BLE_WINDOW_MS after boot and after each short button press;
 *   - while an app is connected, capped at BLE_MAX_CONNECTED_MS on battery.
 * Write callbacks run in the NimBLE host task; they only post values that loop() collects with take*().
 */
#pragma once
#include <Arduino.h>
#include "config.h"

class BleLink {
 public:
  struct TimeSync { uint32_t epochS; int16_t tzMin; bool hasTz; };

  void update(uint32_t now, bool externalPower);  // call every loop; opens/closes the radio
  void openWindow(uint32_t now);                   // boot / short press
  bool active() const { return active_; }          // radio on -> no light sleep
  bool connected() const;

  // Values shown to the app. Safe to call while the radio is off (cached, applied on the next start).
  void setIntake(uint16_t ml);                     // notifies a subscribed app when the value changes
  void setGoal(uint16_t ml);
  void setTime(uint32_t epochS, int16_t tzMin);    // epochS = 0 while the clock is not set

  // Pending app writes (consumed once). Range checks are the caller's job.
  bool takeGoal(uint16_t& ml);
  bool takeTime(TimeSync& t);

  // Called from the NimBLE task by the write callbacks.
  void postGoal(const uint8_t* d, size_t n);
  void postTime(const uint8_t* d, size_t n);

 private:
  void start(uint32_t now);
  void stop();
  void pushValues(bool notifyIntake);

  bool active_ = false;
  bool failed_ = false;
  uint32_t failMs_ = 0;
  bool windowOpen_ = false;
  uint32_t windowStartMs_ = 0, windowLenMs_ = 0;
  bool wasExternal_ = false;
  bool wasConnected_ = false;
  uint32_t connectedSinceMs_ = 0;

  uint16_t intakeMl_ = 0, goalMl_ = DAILY_GOAL_DEFAULT_ML;
  uint32_t epochS_ = 0;
  int16_t tzMin_ = TZ_DEFAULT_MIN;
  uint16_t lastNotifiedIntake_ = 0xFFFF;

  portMUX_TYPE mux_ = portMUX_INITIALIZER_UNLOCKED;
  volatile bool goalPending_ = false, timePending_ = false;
  uint16_t pendGoal_ = 0;
  TimeSync pendTime_ = {0, 0, false};
};
