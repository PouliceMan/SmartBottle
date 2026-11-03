#include "led_ring.h"
#include <Adafruit_NeoPixel.h>

static Adafruit_NeoPixel strip(RING_NUM_LEDS, PIN_RING_DIN, NEO_GRB + NEO_KHZ800);

void LedRing::begin() {
  if (RING_SWITCH_FITTED) {
    pinMode(PIN_RING_EN, OUTPUT);  // takes GPIO21 from UART0 TX (console) to plain GPIO
    digitalWrite(PIN_RING_EN, LOW);
  }
  powered_ = !RING_SWITCH_FITTED;
  strip.begin();                   // DIN output, LOW
  strip.setBrightness(255);  // brightness is applied in showCapped() so the current estimate is exact
  strip.clear();
  strip.show();
  dark_ = true;
}

void LedRing::flash(Rgb c, uint32_t durationMs) {
  if (!enabled_) return;
  mode_ = Mode::FLASH; color_ = c; startMs_ = millis(); durMs_ = durationMs; lastFrameMs_ = 0;
}

void LedRing::breathe(Rgb c, uint32_t durationMs) {
  if (!enabled_) return;
  mode_ = Mode::BREATHE; color_ = c; startMs_ = millis(); durMs_ = durationMs; lastFrameMs_ = 0;
}

void LedRing::progress(float fraction, uint32_t durationMs) {
  if (!enabled_) return;
  mode_ = Mode::PROGRESS; fraction_ = fraction; startMs_ = millis(); durMs_ = durationMs; lastFrameMs_ = 0;
}

void LedRing::off() {
  mode_ = Mode::OFF;
  if (RING_SWITCH_FITTED) {
    powerOff();  // cutting VDD blanks the LEDs; no blank frame needed
  } else if (!dark_) {
    strip.clear();
    strip.show();
  }
  dark_ = true;
  lastMa_ = 0.0f;
}

void LedRing::powerOn(uint32_t now) {
  if (powered_) return;
  digitalWrite(PIN_RING_EN, HIGH);
  powered_ = true;
  powerOnMs_ = now;
}

void LedRing::powerOff() {
  if (!powered_ || !RING_SWITCH_FITTED) return;
  // Order (schematics.md 3.6): DIN LOW first, then VDD off. DIN is already LOW between frames (see header).
  digitalWrite(PIN_RING_EN, LOW);
  powered_ = false;
}

void LedRing::setEnabled(bool en) {
  if (en == enabled_) return;
  enabled_ = en;
  if (!en) off();
}

void LedRing::update() {
  if (mode_ == Mode::OFF) return;
  const uint32_t now = millis();
  if (now - startMs_ >= durMs_) { off(); return; }
  if (now - lastFrameMs_ < RING_FRAME_MS && lastFrameMs_ != 0) return;
  if (!powered_) { powerOn(now); return; }                // first frame waits for VDD to settle
  if (now - powerOnMs_ < RING_POWERUP_MS) return;
  lastFrameMs_ = now;
  render(now);
}

void LedRing::render(uint32_t now) {
  Rgb px[RING_NUM_LEDS];
  const uint32_t t = now - startMs_;
  switch (mode_) {
    case Mode::FLASH:
      for (auto& p : px) p = color_;
      break;
    case Mode::BREATHE: {
      // 2 s period raised-cosine envelope, 0..1
      const float k = 0.5f * (1.0f - cosf(TWO_PI * (t % 2000) / 2000.0f));
      for (auto& p : px) p = {(uint8_t)(color_.r * k), (uint8_t)(color_.g * k), (uint8_t)(color_.b * k)};
      break;
    }
    case Mode::PROGRESS: {
      // Goal reached -> whole ring green; otherwise lit LEDs = round(24 x fraction) in blue, rest off.
      const float f = constrain(fraction_, 0.0f, 1.0f);
      const uint8_t lit = (uint8_t)lroundf(f * RING_NUM_LEDS);
      const Rgb on = (fraction_ >= 1.0f) ? Colors::GREEN : Colors::BLUE;
      for (uint8_t i = 0; i < RING_NUM_LEDS; i++) px[i] = (i < lit) ? on : Rgb{0, 0, 0};
      if (lit == 0) px[0] = {0, 0, 40};  // one dim pixel so "0 %" is visibly different from "ring dead"
      break;
    }
    case Mode::OFF:
      return;
  }
  showCapped(px);
}

// The single place where LED data reaches the ring: global brightness cap + current limiter.
void LedRing::showCapped(const Rgb* px) {
  float sumDuty = 0.0f;  // sum over all channels of value/255 after the brightness cap
  for (uint8_t i = 0; i < RING_NUM_LEDS; i++) {
    sumDuty += (px[i].r + px[i].g + px[i].b) * (RING_MAX_BRIGHTNESS / 255.0f) / 255.0f;
  }
  const float ma = sumDuty * RING_MA_PER_CHANNEL;
  const float limit = (ma > RING_MAX_CURRENT_MA) ? RING_MAX_CURRENT_MA / ma : 1.0f;
  const float k = (RING_MAX_BRIGHTNESS / 255.0f) * limit;
  for (uint8_t i = 0; i < RING_NUM_LEDS; i++) {
    strip.setPixelColor(i, (uint8_t)(px[i].r * k), (uint8_t)(px[i].g * k), (uint8_t)(px[i].b * k));
  }
  strip.show();
  dark_ = false;
  lastMa_ = ma * limit;
}
