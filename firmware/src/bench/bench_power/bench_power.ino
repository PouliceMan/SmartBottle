/**
 * bench_power - wiring-manual steps 7-9: power path, VIN_DET, SYS sense and ring switch (bench B2b/B3/B6.4/B8).
 *
 * Wiring (schematics.md rev C, sections 3.1 and 3.6). The SuperMini stays on laptop USB and its 5V pin is NOT
 * connected to SYS in this test (O14: VBUS/5V diode unverified). Common GND = TP4056 OUT-.
 *   GPIO1  <- SYS -> 100k -> GPIO1 -> 100k -> GND, 100 nF GPIO1-GND   (bench: 2 x 10k is fine)
 *   GPIO20 <- TP4056 IN+ -> 1k + 10k -> GPIO20 -> 2 x 10k -> GND      (no internal pull: it would load the divider)
 *   GPIO21 -> 1k -> Q3 gate, 10k Q3 gate -> GND                       (ring switch; leave open before step 8)
 *   GPIO6  is held LOW so the ring DIN never back-powers an unpowered ring.
 * Serial 115200. Every 500 ms: t_ms, SYS in mV (ADC x divider ratio), VIN_DET, RING_EN and a plain-text state.
 * Every VIN_DET edge is printed at once with a timestamp (plug/unplug USB-C or put the base on the Qi pad).
 * Commands: e = toggle RING_EN | r <ratio> = set divider ratio (default 2.0) | k <mV> = calibrate SYS against a
 *           multimeter reading, e.g. "k 3912" | p = pause / resume the stream
 */
#include <Arduino.h>

constexpr uint8_t PIN_SYS_SENSE = 1, PIN_RING_DIN = 6, PIN_VIN_DET = 20, PIN_RING_EN = 21;
constexpr uint8_t ADC_AVG_N = 16;
constexpr uint16_t SYS_NO_SENSE_MV = 2500;  // same limits as config.h (VBAT_SENSE_MIN_MV / VBAT_EXTERNAL_MV)
constexpr uint16_t SYS_EXTERNAL_MV = 4400;

float dividerRatio = 2.0f;  // 100k/100k or 10k/10k
float calGain = 1.0f;       // set by the 'k' command
bool ringEn = false, streaming = true;
int lastVin = -1;
uint32_t lastPrintMs = 0;
String line;

uint32_t readSysMv() {
  uint32_t s = 0;
  for (uint8_t i = 0; i < ADC_AVG_N; i++) s += analogReadMilliVolts(PIN_SYS_SENSE);
  return (uint32_t)lroundf(s / (float)ADC_AVG_N * dividerRatio * calGain);
}

const char* stateText(uint32_t sysMv, int vin) {
  if (vin == HIGH) return "EXTERNAL POWER (Qi or USB-C): SYS is not VBAT, battery reading invalid";
  if (sysMv < SYS_NO_SENSE_MV) return "NO SENSE: SYS divider not connected or battery missing";
  if (sysMv > SYS_EXTERNAL_MV) return "SYS > 4.4 V with VIN_DET LOW: check the VIN_DET divider";
  return "BATTERY: SYS = VBAT minus the Q1 drop";
}

void setRingEn(bool on) {
  if (!on) digitalWrite(PIN_RING_DIN, LOW);  // DIN LOW before VDD goes away (schematics.md 3.6)
  ringEn = on;
  digitalWrite(PIN_RING_EN, on ? HIGH : LOW);
  Serial.printf("# RING_EN %s\n", on ? "HIGH: ring VDD should read SYS" : "LOW: ring VDD should read ~0 V");
}

void handleCommand(String cmd) {
  cmd.trim();
  if (cmd.length() == 0) return;
  const char c = cmd.charAt(0);
  if (c == 'e') {
    setRingEn(!ringEn);
  } else if (c == 'r') {
    const float r = cmd.substring(1).toFloat();
    if (r < 1.0f || r > 10.0f) { Serial.println("# usage: r <ratio>, e.g. r 2.0"); return; }
    dividerRatio = r;
    Serial.printf("# divider ratio %.3f\n", dividerRatio);
  } else if (c == 'k') {
    const float meterMv = cmd.substring(1).toFloat();
    if (meterMv < 2500.0f || meterMv > 5500.0f) { Serial.println("# usage: k <SYS in mV from the multimeter>"); return; }
    calGain = 1.0f;
    const uint32_t adcMv = readSysMv();
    if (adcMv < SYS_NO_SENSE_MV) { Serial.println("# k refused: ADC reads no SYS (divider not connected?)"); return; }
    calGain = meterMv / (float)adcMv;
    Serial.printf("# ADC said %lu mV, meter %.0f mV -> gain %.4f (report it to firmware if it is far from 1)\n",
                  (unsigned long)adcMv, meterMv, calGain);
  } else if (c == 'p') {
    streaming = !streaming;
  } else {
    Serial.println("# commands: e | r <ratio> | k <mV> | p");
  }
}

void setup() {
  Serial.begin(115200);
  const uint32_t t0 = millis();
  while (!Serial && millis() - t0 < 3000) {}
  pinMode(PIN_RING_DIN, OUTPUT);
  digitalWrite(PIN_RING_DIN, LOW);
  pinMode(PIN_RING_EN, OUTPUT);
  digitalWrite(PIN_RING_EN, LOW);  // ring off at start, same as the 10k gate pull-down at reset
  pinMode(PIN_VIN_DET, INPUT);
  analogSetPinAttenuation(PIN_SYS_SENSE, ADC_11db);
  Serial.println("# bench_power - commands: e | r <ratio> | k <mV> | p");
  Serial.println("t_ms,sys_mV,vin_det,ring_en,state");
}

void loop() {
  while (Serial.available()) {
    const char ch = Serial.read();
    if (ch == '\n' || ch == '\r') { handleCommand(line); line = ""; }
    else line += ch;
  }
  const uint32_t now = millis();
  const int vin = digitalRead(PIN_VIN_DET);
  if (vin != lastVin) {
    if (lastVin >= 0) Serial.printf("# %lu ms: VIN_DET -> %s\n", now, vin ? "HIGH (power plugged in)" : "LOW (unplugged)");
    lastVin = vin;
  }
  if (streaming && now - lastPrintMs >= 500) {
    lastPrintMs = now;
    const uint32_t sys = readSysMv();
    Serial.printf("%lu,%lu,%d,%d,%s\n", now, (unsigned long)sys, vin, ringEn, stateText(sys, vin));
  }
}
