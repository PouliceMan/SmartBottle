#include "load_cell.h"
#include <HX711.h>
#include <Preferences.h>

static HX711 hx;

bool LoadCell::begin() {
  // fastProcessor = true adds 1 us clock half-periods (HX711 needs T >= 0.2 us; the C3 runs at 160 MHz).
  hx.begin(PIN_HX711_DOUT, PIN_HX711_SCK, true);

  Preferences nvs;
  nvs.begin(NVS_NAMESPACE, true);  // read-only
  // Sim: the Wokwi HX711 is not a real bridge, so a stored hardware scale would be wrong -> always the default.
  const bool hasScale = !SIM_BUILD && nvs.isKey(NVS_KEY_SCALE);
  const bool hasOffset = nvs.isKey(NVS_KEY_OFFSET);
  if (hasScale) countsPerGram_ = nvs.getFloat(NVS_KEY_SCALE, LC_DEFAULT_COUNTS_PER_G);
  if (hasOffset) offset_ = nvs.getInt(NVS_KEY_OFFSET, 0);
  nvs.end();

  if (fabsf(countsPerGram_) < 1.0f) countsPerGram_ = LC_DEFAULT_COUNTS_PER_G;  // corrupt value guard
  calibrated_ = hasScale;
  Serial.printf("[LC] scale %.2f counts/g (%s), offset %ld (%s)\n", countsPerGram_,
                hasScale ? "NVS" : "DEFAULT, uncalibrated", (long)offset_, hasOffset ? "NVS" : "none");
  return true;
}

bool LoadCell::update() {
  // DOUT LOW = conversion ready. Only then call read(), so the 24+1 clock shift (~50 us) is the only
  // blocking part. read() disables interrupts during the shift so PD_SCK never stays HIGH > 60 us
  // (that would power the HX711 down).
  if (!hx.is_ready()) return false;
  raw_.push((int32_t)hx.read());
  return true;
}

float LoadCell::sigmaGrams() const {
  return (float)(raw_.stddev(LC_SIGMA_N) / fabs(countsPerGram_));
}

float LoadCell::medianGrams() const {
  const int32_t med = raw_.median(LC_MEDIAN_N);
  return (float)((double)(med - offset_) / countsPerGram_);
}

bool LoadCell::tareFromWindow() {
  if (!windowFull()) return false;
  offset_ = raw_.median(LC_MEDIAN_N);
  Preferences nvs;
  nvs.begin(NVS_NAMESPACE, false);
  nvs.putInt(NVS_KEY_OFFSET, offset_);
  nvs.end();
  Serial.printf("[LC] tare: offset %ld saved to NVS\n", (long)offset_);
  return true;
}

void LoadCell::powerDown() {  // PD_SCK held HIGH -> HX711 < 1 uA
  hx.power_down();
  down_ = true;
}

void LoadCell::powerUp() {
  hx.power_up();
  down_ = false;
  raw_.clear();  // first conversions after power-up need settling (~400 ms at 10 SPS, datasheet)
}
