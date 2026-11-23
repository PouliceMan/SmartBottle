#include "imu.h"
#include <Wire.h>
#include <Adafruit_MPU6050.h>

static Adafruit_MPU6050 mpu;

bool Imu::configure() {
  // Adafruit begin() resets the chip and blocks ~200 ms (only at boot or after a bus recovery).
  if (!mpu.begin(IMU_ADDR, &Wire)) return false;
  mpu.setAccelerometerRange(MPU6050_RANGE_2_G);   // 16384 LSB/g
  mpu.setFilterBandwidth(MPU6050_BAND_21_HZ);     // DLPF ~ Nyquist of the 20 Hz polling
  mpu.setGyroStandby(true, true, true);           // gyro unused: saves ~3.6 mA (datasheet)
  mpu.setClock(MPU6050_INTR_8MHz);                // gyro PLL is off -> internal oscillator
  mpu.setTemperatureStandby(!IMU_TEMP_LOG);       // temp sensor on only for the B8 / O43 thermal log
  // Motion interrupt -> GPIO0 (light-sleep wake source). Latched, active HIGH, cleared by INT_STATUS read.
  mpu.setHighPassFilter(MPU6050_HIGHPASS_0_63_HZ); // motion detector only; data registers unaffected
  mpu.setMotionDetectionThreshold(IMU_MOT_THRESHOLD);
  mpu.setMotionDetectionDuration(IMU_MOT_DURATION);
  mpu.setInterruptPinLatch(true);
  mpu.setInterruptPinPolarity(false);              // active HIGH
  mpu.setMotionInterrupt(true);
  return true;
}

bool Imu::begin() {
  // GY-521 INT is push-pull; the weak pull-down only keeps GPIO0 defined if the IMU is unplugged (bench),
  // so a floating pin cannot wake light sleep at random. GPIO0 is not a strapping pin on the C3.
  pinMode(PIN_IMU_INT, INPUT_PULLDOWN);
  Wire.begin(PIN_I2C_SDA, PIN_I2C_SCL, I2C_CLOCK_HZ);
  Wire.setTimeOut(I2C_TIMEOUT_MS);
  ok_ = configure();
  Serial.printf("[IMU] MPU-6050 %s\n", ok_ ? "OK" : "NOT FOUND (check wiring / 0x68)");
  return ok_;
}

// Raw burst read of ACCEL_XOUT_H..ACCEL_ZOUT_L (0x3B..0x40). Done here instead of Adafruit getEvent()
// because getEvent() cannot report an I2C failure.
bool Imu::readAccel(float a[3]) {
  Wire.beginTransmission(IMU_ADDR);
  Wire.write(0x3B);
  if (Wire.endTransmission(false) != 0) return false;
  if (Wire.requestFrom((uint8_t)IMU_ADDR, (uint8_t)6) != 6) return false;
  for (uint8_t i = 0; i < 3; i++) {
    const int16_t r = (int16_t)((Wire.read() << 8) | Wire.read());
    a[i] = r / IMU_LSB_PER_G - IMU_OFFSET_G[i];
  }
  return true;
}

// TEMP_OUT_H/L (0x41..0x42), signed. Register map: T = raw / 340 + 36.53 degC.
bool Imu::readTempC(float& c) {
  if (!ok_ || !IMU_TEMP_LOG) return false;
  Wire.beginTransmission(IMU_ADDR);
  Wire.write(0x41);
  if (Wire.endTransmission(false) != 0) return false;
  if (Wire.requestFrom((uint8_t)IMU_ADDR, (uint8_t)2) != 2) return false;
  const int16_t r = (int16_t)((Wire.read() << 8) | Wire.read());
  c = r / IMU_TEMP_LSB_PER_C + IMU_TEMP_OFFSET_C;
  return true;
}

bool Imu::sampleNow() {
  float a[3];
  if (!ok_ || !readAccel(a)) {
    // Rate-limit recovery so a missing IMU does not stall the loop with repeated re-inits.
    if (++errors_ >= I2C_MAX_ERRORS && millis() - lastRecoveryMs_ >= IMU_RECOVERY_INTERVAL_MS) {
      lastRecoveryMs_ = millis();
      recoverBus();
    }
    return false;
  }
  errors_ = 0;
  magG_ = sqrtf(a[0] * a[0] + a[1] * a[1] + a[2] * a[2]);
  const float up = IMU_UP_SIGN * a[IMU_UP_AXIS];
  // theta = acos(a_up / |a|); clamp for float round-off
  float c = (magG_ > 0.01f) ? up / magG_ : 0.0f;
  c = constrain(c, -1.0f, 1.0f);
  tiltDeg_ = acosf(c) * RAD_TO_DEG;
  mag_.push(magG_ * GRAVITY_MS2);
  return true;
}

bool Imu::update() {
  const uint32_t now = millis();
  if (now - lastSampleMs_ < IMU_SAMPLE_PERIOD_MS) return false;
  lastSampleMs_ = now;
  return sampleNow();
}

float Imu::sigmaMs2() const { return (float)mag_.stddev(IMU_WINDOW_N); }

bool Imu::restGate() const {
  return ok_ && mag_.full() && magOk() && tiltOk() && sigmaMs2() < IMU_SIGMA_MAX_MS2;
}

bool Imu::consumeMotionInterrupt() {
  if (!ok_) return false;
  return mpu.getMotionInterruptStatus();  // reading INT_STATUS clears the latch
}

void Imu::sleep() {
  if (ok_) mpu.enableSleep(true);
}

// 9-clock bus clear + STOP, then re-init (architecture_fsm.md 3.8). Blocking ~0.3 ms + Adafruit re-init.
void Imu::recoverBus() {
  Serial.println(F("[IMU] I2C errors -> 9-clock bus recovery"));
  Wire.end();
  pinMode(PIN_I2C_SDA, INPUT_PULLUP);
  pinMode(PIN_I2C_SCL, OUTPUT);
  for (uint8_t i = 0; i < 9; i++) {
    digitalWrite(PIN_I2C_SCL, HIGH);
    delayMicroseconds(5);
    digitalWrite(PIN_I2C_SCL, LOW);
    delayMicroseconds(5);
  }
  pinMode(PIN_I2C_SDA, OUTPUT);  // STOP: SDA low -> SCL high -> SDA high
  digitalWrite(PIN_I2C_SDA, LOW);
  delayMicroseconds(5);
  digitalWrite(PIN_I2C_SCL, HIGH);
  delayMicroseconds(5);
  digitalWrite(PIN_I2C_SDA, HIGH);
  delayMicroseconds(5);
  Wire.begin(PIN_I2C_SDA, PIN_I2C_SCL, I2C_CLOCK_HZ);
  Wire.setTimeOut(I2C_TIMEOUT_MS);
  ok_ = configure();
  errors_ = 0;
  mag_.clear();
  Serial.printf("[IMU] re-init %s\n", ok_ ? "OK" : "FAILED");
}
