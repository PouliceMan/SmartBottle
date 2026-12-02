/**
 * bench_ws2812b - WS2812B 24-LED ring bench test with the SmartBottle power cap.
 *
 * Wiring (rev C): DIN -> 330 ohm -> GPIO6. Ring VDD from SYS/VBAT (3.5-4.2 V) or a bench supply <= 4.2 V,
 * 220 uF (>= 100 uF) + 100 nF across VDD/GND at the ring, common GND with the SuperMini. NOT from 5 V (no level shifter).
 * Ring switch (schematics.md 3.6): GPIO21 = RING_EN, HIGH = ring powered. Without the switch GPIO21 is unused.
 * Put a multimeter (mA range) in series with the ring VDD and compare with the printed estimate.
 *
 * Cap (interfaces.md 3): brightness <= 64/255 and estimated total current <= 150 mA. Every frame goes through
 * showCapped(), the same rule as firmware/src/SmartBottle/led_ring.cpp.
 * Commands: r g b w = whole ring one colour (w = worst case, limiter active) | c = chase each LED in order
 *           p = progress demo 0..100 % | 0 = all off (measure quiescent current) | u = toggle cap (bench only!)
 *           e = toggle RING_EN (send '0' first, then 'e': ring current with the switch open should be ~0)
 */
#include <Arduino.h>
#include <Adafruit_NeoPixel.h>

constexpr uint8_t PIN_RING = 6, PIN_RING_EN = 21, N = 24;
constexpr uint8_t MAX_BRIGHTNESS = 64;
constexpr float MAX_MA = 150.0f, MA_PER_CHANNEL = 20.0f;  // 20 mA per channel at 255: assumed rule of thumb

Adafruit_NeoPixel strip(N, PIN_RING, NEO_GRB + NEO_KHZ800);
uint8_t px[N][3];
char mode = '0';
bool capOn = true;
bool ringEn = true;
uint8_t step = 0;
uint32_t lastMs = 0;

float showCapped() {
  float duty = 0;
  const float bscale = capOn ? MAX_BRIGHTNESS / 255.0f : 1.0f;
  for (uint8_t i = 0; i < N; i++) duty += (px[i][0] + px[i][1] + px[i][2]) * bscale / 255.0f;
  const float ma = duty * MA_PER_CHANNEL;
  const float lim = (capOn && ma > MAX_MA) ? MAX_MA / ma : 1.0f;
  const float k = bscale * lim;
  for (uint8_t i = 0; i < N; i++) strip.setPixelColor(i, px[i][0] * k, px[i][1] * k, px[i][2] * k);
  strip.show();
  return ma * lim;
}

void fill(uint8_t r, uint8_t g, uint8_t b) {
  for (uint8_t i = 0; i < N; i++) { px[i][0] = r; px[i][1] = g; px[i][2] = b; }
}

void setup() {
  Serial.begin(115200);
  const uint32_t t0 = millis();
  while (!Serial && millis() - t0 < 3000) {}
  pinMode(PIN_RING_EN, OUTPUT);
  digitalWrite(PIN_RING_EN, HIGH);  // ring powered; give VDD 2 ms to settle before the first frame (assumed)
  delay(2);
  strip.begin();
  strip.setBrightness(255);  // scaling is done in showCapped()
  fill(0, 0, 0);
  showCapped();
  Serial.println("# bench_ws2812b - commands: r g b w c p 0 u e");
}

void loop() {
  if (Serial.available()) {
    const char c = Serial.read();
    if (c == 'u') { capOn = !capOn; Serial.printf("# cap %s\n", capOn ? "ON" : "OFF - keep it short!"); }
    else if (c == 'e') {
      // DIN is LOW between frames (the RMT ends every frame LOW), so cutting VDD never back-powers the ring.
      ringEn = !ringEn;
      digitalWrite(PIN_RING_EN, ringEn ? HIGH : LOW);
      if (ringEn) { delay(2); lastMs = 0; }
      Serial.printf("# RING_EN %s\n", ringEn ? "HIGH (ring powered)" : "LOW (ring unpowered, frames paused)");
    }
    else if (strchr("rgbwcp0", c)) { mode = c; step = 0; lastMs = 0; }
  }
  if (!ringEn) return;                   // never drive DIN into an unpowered ring
  if (millis() - lastMs < 200) return;  // 5 frames/s is enough for a bench test
  lastMs = millis();

  switch (mode) {
    case 'r': fill(255, 0, 0); break;
    case 'g': fill(0, 255, 0); break;
    case 'b': fill(0, 0, 255); break;
    case 'w': fill(255, 255, 255); break;
    case '0': fill(0, 0, 0); break;
    case 'c':  // one LED at a time in index order: verifies all 24 are addressed and the ring direction
      fill(0, 0, 0); px[step % N][1] = 255; step++; break;
    case 'p': {  // progress demo, same rule as the firmware: lit = round(24 x fraction)
      const uint8_t lit = (step / 2) % (N + 1);
      fill(0, 0, 0);
      for (uint8_t i = 0; i < lit; i++) { px[i][1] = (lit == N) ? 255 : 60; px[i][2] = (lit == N) ? 0 : 255; }
      step++;
      break;
    }
  }
  const float ma = showCapped();
  static float lastPrinted = -1;
  if (fabsf(ma - lastPrinted) > 0.5f) {
    Serial.printf("# mode %c: estimated LED current %.1f mA (excl. ~12-24 mA quiescent, assumed)\n", mode, ma);
    lastPrinted = ma;
  }
}
