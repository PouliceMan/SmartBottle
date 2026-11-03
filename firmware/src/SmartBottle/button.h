/**
 * @file button.h
 * @brief Stable-state debounced push button (active LOW) with short / long press classification.
 *
 * A raw level change is accepted only after it has been stable for BUTTON_DEBOUNCE_MS, so bounce on both
 * press and release is rejected. LONG fires while the button is still held (at BUTTON_LONG_MS), so the user
 * gets feedback without having to guess when to let go; SHORT fires on release before that.
 */
#pragma once
#include <Arduino.h>
#include "config.h"

class Button {
 public:
  enum class Event { NONE, SHORT, LONG };

  void begin() {
    pinMode(PIN_BUTTON, INPUT_PULLUP);
    stable_ = raw_ = readPressed();
    changeMs_ = millis();
  }

  Event update() {
    const uint32_t now = millis();
    const bool r = readPressed();
    if (r != raw_) { raw_ = r; changeMs_ = now; }           // restart the stability timer on every edge
    if (raw_ != stable_ && now - changeMs_ >= BUTTON_DEBOUNCE_MS) {
      stable_ = raw_;
      if (stable_) { pressMs_ = now; longFired_ = false; }
      else if (!longFired_) return Event::SHORT;              // released before the long threshold
    }
    if (stable_ && !longFired_ && now - pressMs_ >= BUTTON_LONG_MS) {
      longFired_ = true;
      return Event::LONG;
    }
    return Event::NONE;
  }

  bool busy() const { return stable_ || raw_; }  // pressed or bouncing -> do not sleep

 private:
  static bool readPressed() { return digitalRead(PIN_BUTTON) == LOW; }
  bool raw_ = false, stable_ = false, longFired_ = false;
  uint32_t changeMs_ = 0, pressMs_ = 0;
};
