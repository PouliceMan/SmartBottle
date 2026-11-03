/**
 * bench_button - tare button debounce test (SmartBottle Stage 2).
 *
 * Wiring (rev B): 12x12 tactile switch between GPIO3 and GND, internal pull-up (active LOW).
 * Serial 115200. For every debounced event prints: type (SHORT/LONG), hold time, and how many RAW edges the
 * contact produced for that press (bounce count). Once per second prints the loop rate to prove nothing blocks.
 * Same stable-state rule as firmware/src/SmartBottle/button.h: a level is accepted only after it has been
 * stable for DEBOUNCE_MS; LONG fires while held at LONG_MS, SHORT on release before that.
 * Test: 50 short presses + 10 long presses -> event count must equal press count; note the max bounce count.
 */
#include <Arduino.h>

constexpr uint8_t PIN_BUTTON = 3;
constexpr uint32_t DEBOUNCE_MS = 30;  // schematics.md 3.5: bounce typically < 10 ms (assumed)
constexpr uint32_t LONG_MS = 1500;

bool raw = false, stable = false, longFired = false;
uint32_t changeMs = 0, pressMs = 0, rawEdges = 0, loops = 0, lastRateMs = 0;
uint32_t shortCount = 0, longCount = 0;

void setup() {
  Serial.begin(115200);
  const uint32_t t0 = millis();
  while (!Serial && millis() - t0 < 3000) {}
  pinMode(PIN_BUTTON, INPUT_PULLUP);
  raw = stable = (digitalRead(PIN_BUTTON) == LOW);
  Serial.println("# bench_button - press the button: short (< 1.5 s) and long (>= 1.5 s)");
}

void loop() {
  const uint32_t now = millis();
  loops++;
  const bool r = (digitalRead(PIN_BUTTON) == LOW);
  if (r != raw) { raw = r; changeMs = now; rawEdges++; }
  if (raw != stable && now - changeMs >= DEBOUNCE_MS) {
    stable = raw;
    if (stable) { pressMs = now; longFired = false; }
    else {
      if (!longFired) Serial.printf("SHORT  hold %4lu ms  raw edges %lu  (total short %lu)\n", now - pressMs, rawEdges, ++shortCount);
      rawEdges = 0;  // a clean press+release = 2 edges; more = bounce
    }
  }
  if (stable && !longFired && now - pressMs >= LONG_MS) {
    longFired = true;
    Serial.printf("LONG   at %lu ms (fires while held)  (total long %lu)\n", LONG_MS, ++longCount);
  }
  if (now - lastRateMs >= 1000) {
    if (!stable) Serial.printf("# loop rate %lu /s\n", loops);
    loops = 0;
    lastRateMs = now;
  }
}
