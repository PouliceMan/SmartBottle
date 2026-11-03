/**
 * bench_hx711 - HX711 + load cell bench test and guided calibration (SmartBottle Stage 2).
 *
 * Wiring (rev B): HX711 DOUT -> GPIO7, PD_SCK -> GPIO10, VCC -> 3V3, GND -> GND. Module RATE = 10 SPS.
 * Serial 115200. Streams CSV "t_ms,raw,grams" at the HX711 rate. Commands (type + Enter):
 *   t        tare: offset = mean of 20 readings (base empty or with the empty tumbler)
 *   c <g>    calibrate with a known mass in grams, e.g. "c 500": tare first, then place the mass, then send
 *   n        noise: mean / sigma over 100 readings (counts and grams) - leave the load untouched
 *   s        save scale + offset to NVS (the main sketch reads the same keys)
 *   l        load scale + offset from NVS
 *   p        pause / resume the CSV stream
 * Scale factor printed as counts per gram; grams = (raw - offset) / scale.
 */
#include <Arduino.h>
#include <HX711.h>
#include <Preferences.h>

constexpr uint8_t PIN_HX711_DOUT = 7;
constexpr uint8_t PIN_HX711_SCK = 10;
constexpr char NVS_NAMESPACE[] = "smartbottle";  // must match firmware/src/SmartBottle/config.h
constexpr char NVS_KEY_SCALE[] = "cpg";
constexpr char NVS_KEY_OFFSET[] = "offset";
constexpr uint8_t AVG_N = 20;
constexpr uint8_t NOISE_N = 100;

HX711 hx;
float countsPerGram = 2150.0f;  // assumed default (1 mV/V at 3.3 V, gain 128) until calibrated
double offset = 0.0;
bool streaming = true;
String line;

// Blocking average is fine in a bench sketch: 20 readings at 10 SPS = 2 s.
double averageRaw(uint8_t n) {
  double s = 0.0;
  for (uint8_t i = 0; i < n; i++) s += hx.read();
  return s / n;
}

void noiseTest() {
  Serial.printf("# noise: %u readings, do not touch...\n", NOISE_N);
  static float v[NOISE_N];
  double s = 0.0;
  for (uint8_t i = 0; i < NOISE_N; i++) { v[i] = hx.read(); s += v[i]; }
  const double m = s / NOISE_N;
  double s2 = 0.0;
  for (uint8_t i = 0; i < NOISE_N; i++) s2 += (v[i] - m) * (v[i] - m);
  const double sd = sqrt(s2 / (NOISE_N - 1));
  Serial.printf("# mean %.1f counts, sigma %.1f counts = %.3f g (scale %.2f counts/g)\n",
                m, sd, sd / fabs(countsPerGram), countsPerGram);
}

void handleCommand(String cmd) {
  cmd.trim();
  if (cmd.length() == 0) return;
  const char c = cmd.charAt(0);
  if (c == 't') {
    Serial.println("# tare: keep the load still...");
    offset = averageRaw(AVG_N);
    Serial.printf("# offset = %.1f counts\n", offset);
  } else if (c == 'c') {
    const float mass = cmd.substring(1).toFloat();
    if (mass <= 0.0f) { Serial.println("# usage: c <mass in g>, e.g. c 500"); return; }
    Serial.printf("# calibrating with %.2f g: mass must be on the cradle now...\n", mass);
    const double raw = averageRaw(AVG_N);
    countsPerGram = (float)((raw - offset) / mass);
    Serial.printf("# raw %.1f, offset %.1f -> SCALE = %.3f counts/g. Send 's' to save.\n", raw, offset, countsPerGram);
    if (fabs(countsPerGram) < 100.0f) Serial.println("# WARNING: scale very small - mass on? tare done first?");
  } else if (c == 'n') {
    noiseTest();
  } else if (c == 's') {
    Preferences nvs;
    nvs.begin(NVS_NAMESPACE, false);
    nvs.putFloat(NVS_KEY_SCALE, countsPerGram);
    nvs.putInt(NVS_KEY_OFFSET, (int32_t)lround(offset));
    nvs.end();
    Serial.printf("# saved: scale %.3f counts/g, offset %ld\n", countsPerGram, lround(offset));
  } else if (c == 'l') {
    Preferences nvs;
    nvs.begin(NVS_NAMESPACE, true);
    countsPerGram = nvs.getFloat(NVS_KEY_SCALE, countsPerGram);
    offset = nvs.getInt(NVS_KEY_OFFSET, (int32_t)offset);
    nvs.end();
    Serial.printf("# loaded: scale %.3f counts/g, offset %.0f\n", countsPerGram, offset);
  } else if (c == 'p') {
    streaming = !streaming;
  } else {
    Serial.println("# commands: t | c <g> | n | s | l | p");
  }
}

void setup() {
  Serial.begin(115200);
  const uint32_t t0 = millis();
  while (!Serial && millis() - t0 < 3000) {}
  hx.begin(PIN_HX711_DOUT, PIN_HX711_SCK, true);
  Serial.println("# bench_hx711 - commands: t | c <g> | n | s | l | p");
  handleCommand("l");
  Serial.println("t_ms,raw,grams");
}

void loop() {
  while (Serial.available()) {
    const char ch = Serial.read();
    if (ch == '\n' || ch == '\r') { handleCommand(line); line = ""; }
    else line += ch;
  }
  if (hx.is_ready()) {
    const float raw = hx.read();
    if (streaming) Serial.printf("%lu,%.0f,%.2f\n", millis(), raw, (raw - offset) / countsPerGram);
  }
}
