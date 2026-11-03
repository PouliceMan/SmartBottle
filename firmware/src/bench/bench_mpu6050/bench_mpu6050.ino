/**
 * bench_mpu6050 - MPU-6050 (GY-521) bench test for the SmartBottle rest gate.
 *
 * Wiring (rev B): SDA -> GPIO4, SCL -> GPIO5, INT -> GPIO0, VCC -> 3V3, GND -> GND. Address 0x68 (AD0 LOW).
 * Serial 115200. Prints WHO_AM_I, then CSV at 20 Hz: t_ms,ax_g,ay_g,az_g,mag_g,tilt_deg,sigma_ms2,int,gate
 *   gate = 1 when | |a|-1 g | < 0.04 g, tilt <= 3 deg, sigma(|a|, 30 samples) < 0.05 m/s^2 (mathematical_models.md 2.2)
 * Commands: z = zero offsets (board flat and still, +Z up; 200 samples) -> copy the printed values into
 *               IMU_OFFSET_G in firmware/src/SmartBottle/config.h
 *           p = pause / resume stream
 * The INT column shows the latched motion interrupt (tap the table to see it go to 1; it is cleared after printing).
 */
#include <Arduino.h>
#include <Wire.h>
#include <Adafruit_MPU6050.h>

constexpr uint8_t PIN_SDA = 4, PIN_SCL = 5, PIN_INT = 0, ADDR = 0x68;
constexpr float LSB_PER_G = 16384.0f;  // +-2 g range
constexpr float G = 9.80665f;
constexpr uint8_t WIN = 30;

Adafruit_MPU6050 mpu;
float off[3] = {0, 0, 0};
float win[WIN];
uint8_t wi = 0, wn = 0;
bool streaming = true;
uint32_t lastMs = 0;

bool readAccel(float a[3]) {
  Wire.beginTransmission(ADDR);
  Wire.write(0x3B);
  if (Wire.endTransmission(false) != 0) return false;
  if (Wire.requestFrom((uint8_t)ADDR, (uint8_t)6) != 6) return false;
  for (uint8_t i = 0; i < 3; i++) a[i] = (int16_t)((Wire.read() << 8) | Wire.read()) / LSB_PER_G;
  return true;
}

uint8_t whoAmI() {
  Wire.beginTransmission(ADDR);
  Wire.write(0x75);
  if (Wire.endTransmission(false) != 0) return 0;
  if (Wire.requestFrom((uint8_t)ADDR, (uint8_t)1) != 1) return 0;
  return Wire.read();
}

void zeroOffsets() {
  Serial.println("# zeroing: keep flat and still...");
  double s[3] = {0, 0, 0};
  uint16_t n = 0;
  while (n < 200) {
    float a[3];
    if (readAccel(a)) { for (uint8_t i = 0; i < 3; i++) s[i] += a[i]; n++; }
    delay(5);
  }
  off[0] = s[0] / n; off[1] = s[1] / n; off[2] = s[2] / n - 1.0f;  // +Z up assumed
  Serial.printf("# IMU_OFFSET_G = {%.4ff, %.4ff, %.4ff}\n", off[0], off[1], off[2]);
}

void setup() {
  Serial.begin(115200);
  const uint32_t t0 = millis();
  while (!Serial && millis() - t0 < 3000) {}
  pinMode(PIN_INT, INPUT_PULLDOWN);
  Wire.begin(PIN_SDA, PIN_SCL, 400000);
  Wire.setTimeOut(50);
  Serial.printf("# WHO_AM_I = 0x%02X (expect 0x68)\n", whoAmI());
  if (!mpu.begin(ADDR, &Wire)) { Serial.println("# MPU-6050 not found - check wiring"); }
  mpu.setAccelerometerRange(MPU6050_RANGE_2_G);
  mpu.setFilterBandwidth(MPU6050_BAND_21_HZ);
  mpu.setHighPassFilter(MPU6050_HIGHPASS_0_63_HZ);
  mpu.setMotionDetectionThreshold(10);  // same as config.h IMU_MOT_THRESHOLD
  mpu.setMotionDetectionDuration(5);
  mpu.setInterruptPinLatch(true);
  mpu.setInterruptPinPolarity(false);
  mpu.setMotionInterrupt(true);
  Serial.println("# commands: z (zero offsets) | p (pause)");
  Serial.println("t_ms,ax_g,ay_g,az_g,mag_g,tilt_deg,sigma_ms2,int,gate");
}

void loop() {
  while (Serial.available()) {
    const char c = Serial.read();
    if (c == 'z') zeroOffsets();
    if (c == 'p') streaming = !streaming;
  }
  if (millis() - lastMs < 50) return;  // 20 Hz
  lastMs = millis();

  float a[3];
  if (!readAccel(a)) { Serial.println("# I2C read failed"); return; }
  for (uint8_t i = 0; i < 3; i++) a[i] -= off[i];
  const float mag = sqrtf(a[0] * a[0] + a[1] * a[1] + a[2] * a[2]);
  const float tilt = acosf(constrain(a[2] / mag, -1.0f, 1.0f)) * RAD_TO_DEG;

  win[wi] = mag * G; wi = (wi + 1) % WIN; if (wn < WIN) wn++;
  float m = 0, s2 = 0;
  for (uint8_t i = 0; i < wn; i++) m += win[i];
  m /= wn;
  for (uint8_t i = 0; i < wn; i++) s2 += (win[i] - m) * (win[i] - m);
  const float sigma = (wn > 1) ? sqrtf(s2 / (wn - 1)) : 0.0f;

  const int intPin = digitalRead(PIN_INT);
  if (intPin) mpu.getMotionInterruptStatus();  // clear the latch
  const bool gate = (wn == WIN) && fabsf(mag - 1.0f) < 0.04f && tilt <= 3.0f && sigma < 0.05f;
  if (streaming) {
    Serial.printf("%lu,%.4f,%.4f,%.4f,%.4f,%.2f,%.4f,%d,%d\n", lastMs, a[0], a[1], a[2], mag, tilt, sigma, intPin, gate);
  }
}
