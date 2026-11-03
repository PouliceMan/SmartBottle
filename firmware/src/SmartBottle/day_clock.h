/**
 * @file day_clock.h
 * @brief Day boundary for the daily intake total (decision O27): local midnight from the BLE-synced clock,
 *        or every 24 h after boot while no time has been set. Pure logic, no Arduino calls (host-testable).
 *
 * Local day number = floor((utc + tz_min * 60) / 86400). Floor (not truncation) keeps it right for any epoch.
 */
#pragma once
#include <stdint.h>

namespace DayClock {

inline int32_t localDay(int64_t utcEpochS, int16_t tzMin) {
  const int64_t local = utcEpochS + (int64_t)tzMin * 60;
  int64_t d = local / 86400;
  if (local % 86400 < 0) d -= 1;
  return (int32_t)d;
}

// Tracks the current day and reports a rollover exactly once per new day.
class Tracker {
 public:
  // Clock-based check. Returns true when a new local day has started since the last call.
  // The first call after a sync only latches the day (the total so far belongs to today).
  // A clock moved backwards (re-sync) never resets: it only moves the latch.
  bool checkClock(int64_t utcEpochS, int16_t tzMin) {
    const int32_t d = localDay(utcEpochS, tzMin);
    if (!latched_) { latched_ = true; day_ = d; return false; }
    if (d > day_) { day_ = d; return true; }
    if (d < day_) day_ = d;
    return false;
  }
  // Fallback without a clock: rollover every periodMs after the reference (boot). Wrap-safe for uint32 millis.
  bool checkUptime(uint32_t nowMs, uint32_t periodMs) {
    if (nowMs - refMs_ >= periodMs) { refMs_ += periodMs; return true; }
    return false;
  }
  void startUptime(uint32_t nowMs) { refMs_ = nowMs; }
  void unlatch() { latched_ = false; }   // call when tz changes so the new offset re-latches without a reset
  bool latched() const { return latched_; }
  int32_t day() const { return day_; }

 private:
  bool latched_ = false;
  int32_t day_ = 0;
  uint32_t refMs_ = 0;
};

}  // namespace DayClock
