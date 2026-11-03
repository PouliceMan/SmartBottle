/**
 * bench_hello - wiring-manual step 1: ESP32-C3 SuperMini smoke test (SmartBottle Stage 2, bench B1).
 *
 * Wiring: nothing but the USB-C cable to the laptop. Board option CDCOnBoot=cdc.
 * Serial 115200. Prints chip info once, then every second: uptime, free heap and the level of every GPIO the
 * product uses, read with the internal pull-up. With nothing connected every pin must read 1; a 0 means a solder
 * bridge or a short to GND on the header. The onboard blue LED (GPIO8, active LOW) blinks at 1 Hz.
 * GPIO2/8/9 (strapping) and 18/19 (USB) are not touched as inputs.
 */
#include <Arduino.h>

constexpr uint8_t PIN_LED = 8;  // onboard blue LED, active LOW (strapping pin: only driven after boot)
constexpr uint8_t PINS[] = {0, 1, 3, 4, 5, 6, 7, 10, 20, 21};  // rev C pin map, schematics.md section 1

uint32_t lastBlinkMs = 0, lastPrintMs = 0;
bool ledOn = false;

void setup() {
  Serial.begin(115200);
  const uint32_t t0 = millis();
  while (!Serial && millis() - t0 < 3000) {}
  pinMode(PIN_LED, OUTPUT);
  digitalWrite(PIN_LED, HIGH);  // off
  for (uint8_t p : PINS) pinMode(p, INPUT_PULLUP);  // GPIO20/21 leave UART0 here; that is intended
  Serial.printf("# bench_hello - chip %s rev %u, %u core(s), %lu MHz, flash %lu bytes, free heap %lu bytes\n",
                ESP.getChipModel(), ESP.getChipRevision(), ESP.getChipCores(), (unsigned long)ESP.getCpuFreqMHz(),
                (unsigned long)ESP.getFlashChipSize(), (unsigned long)ESP.getFreeHeap());
  Serial.print("# pin check order: GPIO");
  for (uint8_t p : PINS) Serial.printf(" %u", p);
  Serial.println(" (all must read 1 with nothing connected)");
}

void loop() {
  const uint32_t now = millis();
  if (now - lastBlinkMs >= 500) {
    lastBlinkMs = now;
    ledOn = !ledOn;
    digitalWrite(PIN_LED, ledOn ? LOW : HIGH);
  }
  if (now - lastPrintMs >= 1000) {
    lastPrintMs = now;
    Serial.printf("t=%6lu s  heap=%6lu  pins:", now / 1000, (unsigned long)ESP.getFreeHeap());
    bool allHigh = true;
    for (uint8_t p : PINS) {
      const int v = digitalRead(p);
      allHigh &= (v == HIGH);
      Serial.printf(" %d", v);
    }
    Serial.println(allHigh ? "  OK" : "  <- a pin reads 0: check for a short");
  }
}
