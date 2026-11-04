/**
 * @file imu.h
 * @brief MPU-6050 rest gate: |a|, tilt, rolling sigma of |a|, motion interrupt, I2C bus recovery.
 */
#pragma once
#include <Arduino.h>
#include "config.h"
#include "rolling_window.h"

class Imu {
 public:
  bool begin();
  bool update();                 // samples at 20 Hz (non-blocking); true when a new sample was taken
  bool sampleNow();              // one immediate sample (idle wake check)
  void clearWindow() { mag_.clear(); }

  // Instantaneous checks on the newest sample
  bool magOk() const { return fabsf(magG_ - 1.0f) < ACCEL_MAG_TOL_G; }
  bool tiltOk() const { return tiltDeg_ <= TILT_MAX_DEG; }
  // Full IMU gate (mathematical_models.md 2.2), without the 1.5 s hold (the FSM times the hold)
  bool restGate() const;

  float magG() const { return magG_; }
  float tiltDeg() const { return tiltDeg_; }
  float sigmaMs2() const;
  bool ok() const { return ok_; }

  bool consumeMotionInterrupt(); // reads + clears the latched INT_STATUS (INT pin goes LOW again)
  void sleep();                  // MPU-6050 sleep mode (shutdown)
  bool readTempC(float& c);      // die temperature (thermal proxy, IMU_TEMP_LOG); false if unavailable

 private:
  bool readAccel(float a[3]);
  bool configure();
  void recoverBus();

  RollingWindow<float, IMU_WINDOW_N> mag_;  // |a| in m/s^2
  float magG_ = 0.0f;
  float tiltDeg_ = 90.0f;
  uint32_t lastSampleMs_ = 0;
  uint8_t errors_ = 0;
  uint32_t lastRecoveryMs_ = 0;
  bool ok_ = false;
};
