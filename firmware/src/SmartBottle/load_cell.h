/**
 * @file load_cell.h
 * @brief HX711 load-cell front end: non-blocking sampling, median/sigma windows, NVS calibration.
 */
#pragma once
#include <Arduino.h>
#include "config.h"
#include "rolling_window.h"

class LoadCell {
 public:
  bool begin();                 // loads scale + offset from NVS
  bool update();                // non-blocking; true when a new HX711 sample was taken
  void clearWindow() { raw_.clear(); }

  bool windowFull() const { return raw_.count() >= LC_MEDIAN_N; }
  float sigmaGrams() const;     // sigma of the last LC_SIGMA_N readings
  float medianGrams() const;    // median of the last LC_MEDIAN_N readings, net of tare
  bool sloshGateOk() const { return raw_.count() >= LC_SIGMA_N && sigmaGrams() <= LC_SIGMA_MAX_G; }

  bool tareFromWindow();        // offset = median raw of the window; persisted to NVS
  bool isCalibrated() const { return calibrated_; }
  float countsPerGram() const { return countsPerGram_; }
  int32_t offset() const { return offset_; }
  int32_t lastRaw() const { return raw_.count() ? raw_.newest() : 0; }
  float newestGrams() const { return (float)((double)(lastRaw() - offset_) / countsPerGram_); }  // one sample, net
  bool poweredDown() const { return down_; }

  void powerDown();
  void powerUp();

 private:
  RollingWindow<int32_t, LC_MEDIAN_N> raw_;
  float countsPerGram_ = LC_DEFAULT_COUNTS_PER_G;
  int32_t offset_ = 0;
  bool calibrated_ = false;
  bool down_ = false;
};
