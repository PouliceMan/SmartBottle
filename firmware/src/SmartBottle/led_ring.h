/**
 * @file led_ring.h
 * @brief WS2812B 24-LED ring: non-blocking animations with ONE place that enforces the power cap.
 *
 * Cap (interfaces.md 3): every frame is scaled by RING_MAX_BRIGHTNESS/255, then the estimated total current
 * (sum of channel duty x RING_MA_PER_CHANNEL) is limited to RING_MAX_CURRENT_MA.
 *
 * Rev C ring switch (RING_EN, schematics.md 3.6): the ring is powered only while an animation runs, which
 * removes its 12-24 mA quiescent current (runtime target B). DIN is LOW whenever no frame is being sent
 * (begin() drives it LOW, the RMT ends every frame LOW), so cutting VDD never back-powers the ring via DIN.
 * Rev Z (RING_SWITCH_FITTED = false): the ring stays powered; begin() and off() send one all-off frame and
 * GPIO21 is never touched. The quiescent 12-24 mA (assumed) remains.
 */
#pragma once
#include <Arduino.h>
#include "config.h"

struct Rgb { uint8_t r, g, b; };

namespace Colors {
constexpr Rgb GREEN  = {0, 255, 0};
constexpr Rgb CYAN   = {0, 180, 255};
constexpr Rgb AMBER  = {255, 120, 0};
constexpr Rgb WHITE  = {255, 255, 255};
constexpr Rgb RED    = {255, 0, 0};
constexpr Rgb BLUE   = {0, 60, 255};
}

class LedRing {
 public:
  void begin();
  void update();                                  // call every loop; renders at RING_FRAME_MS

  void flash(Rgb c, uint32_t durationMs);
  void breathe(Rgb c, uint32_t durationMs);
  void progress(float fraction, uint32_t durationMs); // fraction of the daily goal, 0..1+
  void off();

  void setEnabled(bool en);                       // false = power-gated (charging / low battery)
  bool enabled() const { return enabled_; }
  bool powered() const { return powered_; }
  bool idle() const { return mode_ == Mode::OFF; }
  float lastCurrentMa() const { return lastMa_; }

 private:
  enum class Mode { OFF, FLASH, BREATHE, PROGRESS };
  void render(uint32_t now);
  void showCapped(const Rgb* px);
  void powerOn(uint32_t now);
  void powerOff();

  Mode mode_ = Mode::OFF;
  Rgb color_ = {0, 0, 0};
  float fraction_ = 0.0f;
  uint32_t startMs_ = 0, durMs_ = 0, lastFrameMs_ = 0;
  bool enabled_ = true;
  bool dark_ = true;      // ring currently all-off (avoids re-sending blank frames)
  bool powered_ = false;  // RING_EN state (always true when RING_SWITCH_FITTED is false)
  uint32_t powerOnMs_ = 0;
  float lastMa_ = 0.0f;
};
