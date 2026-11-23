/**
 * bench_trio - combined bench test of the three modules wired so far: HX711 + load cell, MPU-6050 (GY-521) and
 * the TP4056 charger (seen through VIN_DET and the SYS/battery divider). No ring, no button, no BLE.
 *
 * Wiring (electronics/schematics.md section 1, Tier 0 rev Z):
 *   HX711    DOUT -> GPIO7, PD_SCK -> GPIO10, VCC -> 3V3, GND -> GND. Module RATE = 10 SPS.
 *   MPU-6050 SDA -> GPIO4, SCL -> GPIO5, INT -> GPIO0, VCC -> 3V3, GND -> GND. Address 0x68 (AD0 LOW).
 *   TP4056   IN+ -> 1k + 10k -> GPIO20 (VIN_DET) -> 2 x 10k -> GND     (HIGH = USB-C charger present, no internal pull)
 *            SYS (OUT+) -> 3 x 10k -> GPIO1 -> 3 x 10k -> GND, 100 nF GPIO1-GND   (ADC1, 11 dB, ratio 2)
 * SAFETY (O14): do not feed the SuperMini 5V pin from SYS/battery while its USB is in the laptop until the
 * USB/5V diode is verified (bench step B0.6). For this test: SuperMini on laptop USB, common GND = TP4056 OUT-.
 *
 * Serial 115200. Startup self-check prints one PASS/FAIL line per module and the sketch keeps running if a
 * module is missing. Then one status line per second:
 *   HX raw counts, grams, sigma over the last 20 samples | accel x/y/z and |a| in g, die temperature, INT pin |
 *   VIN_DET, SYS voltage.
 * Grams carry a '*' until both a tare and a calibration (or an NVS scale from bench_hx711) are in place.
 * While VIN_DET is HIGH the GPIO1 reading is the CHARGE voltage (TP4056 CC/CV), not the battery rest voltage.
 * Commands (type + Enter):
 *   t        tare: offset = mean of 20 readings (keep the load still, 2 s)
 *   c <g>    calibrate with a known mass in grams, e.g. "c 500": tare first, then place the mass, then send
 *   s        run the self-check again (after fixing a wire)
 *   p        pause / resume the status line
 *   h        help
 * Scale and offset are read from NVS at boot if bench_hx711 saved them; this sketch never writes NVS
 * (use bench_hx711 'c' + 's' for the calibration that the main sketch uses).
 */
#include <Arduino.h>
#include <Wire.h>
#include <HX711.h>
#include <Adafruit_MPU6050.h>
#include <Preferences.h>

// ---- Pins (schematics.md section 1; same as firmware/src/SmartBottle/config.h) ----
constexpr uint8_t PIN_IMU_INT = 0, PIN_SYS_SENSE = 1, PIN_I2C_SDA = 4, PIN_I2C_SCL = 5;
constexpr uint8_t PIN_HX711_DOUT = 7, PIN_HX711_SCK = 10, PIN_VIN_DET = 20;

// ---- HX711 ----
constexpr char NVS_NAMESPACE[] = "smartbottle";  // must match firmware/src/SmartBottle/config.h
constexpr char NVS_KEY_SCALE[] = "cpg";
constexpr char NVS_KEY_OFFSET[] = "offset";
constexpr float DEFAULT_COUNTS_PER_G = 2150.0f;  // assumed (config.h LC_DEFAULT_COUNTS_PER_G) until calibrated
constexpr uint8_t AVG_N = 20;                    // tare / calibration average: 2 s at 10 SPS
constexpr uint8_t NOISE_N = 20;                  // sigma window of the status line: last 2 s at 10 SPS
constexpr uint32_t HX_READY_TIMEOUT_MS = 1500;   // power-up settling is about 400 ms at 10 SPS
constexpr uint32_t HX_STALE_MS = 1000;           // no sample for this long = "no data" in the status line
constexpr uint32_t JOB_TIMEOUT_MS = 6000;        // tare / calibration gives up without samples
constexpr long HX_RAW_MAX = 8388607L;            // 24-bit two's complement full scale
constexpr long HX_RAW_MIN = -8388608L;
constexpr float SCALE_MIN_ABS = 100.0f;          // below this the calibration is implausible (bench_hx711)

// ---- MPU-6050 ----
constexpr uint8_t IMU_ADDR = 0x68;
constexpr uint8_t REG_ACCEL_XOUT_H = 0x3B, REG_PWR_MGMT_1 = 0x6B, REG_WHO_AM_I = 0x75;
constexpr uint8_t WHO_AM_I_EXPECTED = 0x68;
constexpr float IMU_LSB_PER_G = 16384.0f;        // +-2 g range (register map)
constexpr float IMU_TEMP_LSB_PER_C = 340.0f;     // register map: T = raw / 340 + 36.53
constexpr float IMU_TEMP_OFFSET_C = 36.53f;
constexpr uint32_t I2C_CLOCK_HZ = 400000;
constexpr uint16_t I2C_TIMEOUT_MS = 50;
constexpr uint8_t IMU_MOT_THRESHOLD = 10;        // same as config.h (about 20 mg)
constexpr uint8_t IMU_MOT_DURATION = 5;

// ---- Power ----
constexpr float SYS_DIVIDER_RATIO = 2.0f;        // 3 x 10k over 3 x 10k
constexpr uint8_t ADC_AVG_N = 16;
constexpr float VBAT_PLAUSIBLE_MIN_V = 3.0f;
constexpr float VBAT_PLAUSIBLE_MAX_V = 4.3f;
constexpr float VBAT_OPEN_V = 0.3f;              // below: nothing on the divider
constexpr uint32_t PULL_SETTLE_MS = 2;

constexpr uint32_t STATUS_PERIOD_MS = 1000;      // 1 Hz status line
constexpr uint32_t SERIAL_WAIT_MS = 3000;

enum class Job : uint8_t { NONE, TARE, CALIBRATE };

HX711 hx;
Adafruit_MPU6050 mpu;
String line;

float countsPerGram = DEFAULT_COUNTS_PER_G;
double offsetCounts = 0.0;
bool scaleKnown = false, tareKnown = false;
long hxWin[NOISE_N];
uint8_t hxIdx = 0, hxCount = 0;
long hxLastRaw = 0;
uint32_t hxLastMs = 0;
bool hxSeen = false;

Job job = Job::NONE;
double jobSum = 0.0;
uint8_t jobN = 0;
float jobMass = 0.0f;
uint32_t jobStartMs = 0;

bool mpuAwake = false;   // registers readable (library begin OK, or woken by hand)
bool mpuLibOk = false;   // Adafruit begin() accepted the chip -> motion INT configured
bool streaming = true;
int lastVin = -1;
uint32_t lastStatusMs = 0;

// ------------------------------------------------------------------ HX711
bool hxWaitReady(uint32_t timeoutMs) {
  const uint32_t t0 = millis();
  while (!hx.is_ready()) {
    if (millis() - t0 >= timeoutMs) return false;
    yield();
  }
  return true;
}

float hxSigmaCounts() {
  if (hxCount < 2) return 0.0f;
  double m = 0.0, s2 = 0.0;
  for (uint8_t i = 0; i < hxCount; i++) m += hxWin[i];
  m /= hxCount;
  for (uint8_t i = 0; i < hxCount; i++) s2 += (hxWin[i] - m) * (hxWin[i] - m);
  return (float)sqrt(s2 / (hxCount - 1));
}

void finishJob() {
  const double mean = jobSum / jobN;
  if (job == Job::TARE) {
    offsetCounts = mean;
    tareKnown = true;
    Serial.printf("# tare done: offset = %.1f counts\n", offsetCounts);
  } else if (job == Job::CALIBRATE) {
    const float scale = (float)((mean - offsetCounts) / jobMass);
    Serial.printf("# raw %.1f, offset %.1f, mass %.2f g -> SCALE = %.3f counts/g\n", mean, offsetCounts, jobMass, scale);
    if (fabsf(scale) < SCALE_MIN_ABS) {
      Serial.println("# WARNING: scale very small - mass on? tare done first? Scale NOT applied.");
    } else {
      countsPerGram = scale;
      scaleKnown = true;
      Serial.println("# applied for this session only (not saved). Use bench_hx711 'c' + 's' to store it in NVS.");
    }
  }
  job = Job::NONE;
}

void startJob(Job j, float mass) {
  job = j;
  jobSum = 0.0;
  jobN = 0;
  jobMass = mass;
  jobStartMs = millis();
}

void onHxSample(long raw, uint32_t now) {
  hxLastRaw = raw;
  hxLastMs = now;
  hxSeen = true;
  hxWin[hxIdx] = raw;
  hxIdx = (hxIdx + 1) % NOISE_N;
  if (hxCount < NOISE_N) hxCount++;
  if (job != Job::NONE) {
    jobSum += raw;
    if (++jobN >= AVG_N) finishJob();
  }
}

bool checkHx711() {
  if (!hxWaitReady(HX_READY_TIMEOUT_MS)) {
    Serial.printf("[FAIL] HX711    DOUT never went LOW within %lu ms - check VCC/GND, DOUT -> GPIO%u, PD_SCK -> GPIO%u\n",
                  (unsigned long)HX_READY_TIMEOUT_MS, PIN_HX711_DOUT, PIN_HX711_SCK);
    return false;
  }
  const long raw = lround(hx.read());
  // A real HX711 drives DOUT HIGH after the read until the next conversion (100 ms at 10 SPS).
  if (hx.is_ready() && raw == 0) {
    Serial.printf("[FAIL] HX711    DOUT stuck LOW (reads 0, never returns HIGH) - check DOUT -> GPIO%u\n", PIN_HX711_DOUT);
    return false;
  }
  if (raw >= HX_RAW_MAX || raw <= HX_RAW_MIN) {
    Serial.printf("[FAIL] HX711    chip answers but raw = %ld is at full scale - load cell wires (E+/E-/A+/A-)?\n", raw);
    return false;
  }
  Serial.printf("[PASS] HX711    ready, raw = %ld counts\n", raw);
  return true;
}

// ------------------------------------------------------------------ MPU-6050
int readReg(uint8_t reg) {  // -1 = no answer
  Wire.beginTransmission(IMU_ADDR);
  Wire.write(reg);
  if (Wire.endTransmission(false) != 0) return -1;
  if (Wire.requestFrom((uint8_t)IMU_ADDR, (uint8_t)1) != 1) return -1;
  return Wire.read();
}

bool writeReg(uint8_t reg, uint8_t value) {
  Wire.beginTransmission(IMU_ADDR);
  Wire.write(reg);
  Wire.write(value);
  return Wire.endTransmission() == 0;
}

// Accel (g) and die temperature (deg C) in one burst: 0x3B..0x42.
bool readImu(float a[3], float& tempC) {
  Wire.beginTransmission(IMU_ADDR);
  Wire.write(REG_ACCEL_XOUT_H);
  if (Wire.endTransmission(false) != 0) return false;
  if (Wire.requestFrom((uint8_t)IMU_ADDR, (uint8_t)8) != 8) return false;
  for (uint8_t i = 0; i < 3; i++) {
    const uint8_t hi = Wire.read();
    const uint8_t lo = Wire.read();
    a[i] = (int16_t)((hi << 8) | lo) / IMU_LSB_PER_G;
  }
  const uint8_t hi = Wire.read();
  const uint8_t lo = Wire.read();
  tempC = (int16_t)((hi << 8) | lo) / IMU_TEMP_LSB_PER_C + IMU_TEMP_OFFSET_C;
  return true;
}

bool checkMpu6050() {
  mpuAwake = false;
  mpuLibOk = false;
  const int who = readReg(REG_WHO_AM_I);
  if (who < 0) {
    Serial.printf("[FAIL] MPU-6050 no answer at 0x%02X - check VCC/GND, SDA -> GPIO%u, SCL -> GPIO%u, AD0 LOW\n",
                  IMU_ADDR, PIN_I2C_SDA, PIN_I2C_SCL);
    return false;
  }
  if (mpu.begin(IMU_ADDR, &Wire)) {
    mpu.setAccelerometerRange(MPU6050_RANGE_2_G);
    mpu.setFilterBandwidth(MPU6050_BAND_21_HZ);
    mpu.setHighPassFilter(MPU6050_HIGHPASS_0_63_HZ);
    mpu.setMotionDetectionThreshold(IMU_MOT_THRESHOLD);
    mpu.setMotionDetectionDuration(IMU_MOT_DURATION);
    mpu.setInterruptPinLatch(true);
    mpu.setInterruptPinPolarity(false);
    mpu.setMotionInterrupt(true);
    mpuAwake = true;
    mpuLibOk = true;
    Serial.printf("[PASS] MPU-6050 WHO_AM_I = 0x%02X, begin OK, motion INT armed (tap the table: INT -> 1)\n", who);
    return true;
  }
  // The chip answers but the library refuses it (WHO_AM_I != 0x68 = clone, or init failed). Wake it by hand so
  // the raw registers can still be read; the temperature formula is only valid for a genuine MPU-6050.
  mpuAwake = writeReg(REG_PWR_MGMT_1, 0x01);  // clear SLEEP, clock = gyro X PLL
  Serial.printf("[FAIL] MPU-6050 WHO_AM_I = 0x%02X (expect 0x%02X), library begin refused - %s\n", who, WHO_AM_I_EXPECTED,
                mpuAwake ? "raw accel shown anyway, INT not armed, temperature may be wrong" : "wake-up write failed too");
  return false;
}

// ------------------------------------------------------------------ TP4056 / power
float readSysVolts() {
  uint32_t s = 0;
  for (uint8_t i = 0; i < ADC_AVG_N; i++) s += analogReadMilliVolts(PIN_SYS_SENSE);
  return s / (float)ADC_AVG_N * SYS_DIVIDER_RATIO / 1000.0f;
}

// VIN_DET has no pull of its own in normal use (it would load the divider). For the self-check only, the weak
// internal pulls (about 45 kOhm) are switched on briefly: a pin that follows both pulls is not connected.
// With the 11k / 20k divider fitted the pulls cannot move the pin across the logic threshold (not verified on hardware).
bool checkVinDet() {
  pinMode(PIN_VIN_DET, INPUT_PULLDOWN);
  delay(PULL_SETTLE_MS);
  const int withPullDown = digitalRead(PIN_VIN_DET);
  pinMode(PIN_VIN_DET, INPUT_PULLUP);
  delay(PULL_SETTLE_MS);
  const int withPullUp = digitalRead(PIN_VIN_DET);
  pinMode(PIN_VIN_DET, INPUT);
  delay(PULL_SETTLE_MS);
  const int level = digitalRead(PIN_VIN_DET);
  if (withPullDown == LOW && withPullUp == HIGH) {
    Serial.printf("[FAIL] VIN_DET  GPIO%u floats (follows the internal pulls) - divider not connected?\n", PIN_VIN_DET);
    return false;
  }
  Serial.printf("[PASS] VIN_DET  %s\n", level == HIGH ? "HIGH = USB-C charger present (charging or charge finished)"
                                                      : "LOW = no charger, running on battery (plug USB-C in to see HIGH)");
  return true;
}

bool checkBattery() {
  const float v = readSysVolts();
  const bool charging = digitalRead(PIN_VIN_DET) == HIGH;
  const char* note = charging ? " (VIN_DET HIGH: this is the charge voltage, not the rest voltage)" : "";
  if (v < VBAT_OPEN_V) {
    Serial.printf("[FAIL] BATTERY  SYS = %.2f V - divider not connected? (SYS -> 3 x 10k -> GPIO%u -> 3 x 10k -> GND)\n",
                  v, PIN_SYS_SENSE);
    return false;
  }
  if (v < VBAT_PLAUSIBLE_MIN_V || v > VBAT_PLAUSIBLE_MAX_V) {
    Serial.printf("[FAIL] BATTERY  SYS = %.2f V, outside %.1f-%.1f V - check the divider (ratio %.1f) and the cell%s\n",
                  v, VBAT_PLAUSIBLE_MIN_V, VBAT_PLAUSIBLE_MAX_V, SYS_DIVIDER_RATIO, note);
    return false;
  }
  Serial.printf("[PASS] BATTERY  SYS = %.2f V%s\n", v, note);
  return true;
}

void selfCheck() {
  Serial.println("# ---- self-check ----");
  uint8_t pass = 0;
  pass += checkMpu6050() ? 1 : 0;
  pass += checkHx711() ? 1 : 0;
  pass += checkVinDet() ? 1 : 0;
  pass += checkBattery() ? 1 : 0;
  Serial.printf("# ---- %u of 4 checks passed; continuing with what is there ----\n", pass);
}

// ------------------------------------------------------------------ commands
void printHelp() {
  Serial.println("# commands: t (tare) | c <g> (calibrate, e.g. c 500) | s (self-check) | p (pause) | h (help)");
  Serial.println("# grams with '*' = not tared and/or not calibrated yet. SYS while VIN_DET=1 = charge voltage.");
}

void handleCommand(String cmd) {
  cmd.trim();
  if (cmd.length() == 0) return;
  const char c = cmd.charAt(0);
  if (c == 't' || c == 'c') {
    if (job != Job::NONE) { Serial.println("# busy: tare/calibration already running"); return; }
    if (!hxSeen || millis() - hxLastMs > HX_STALE_MS) { Serial.println("# refused: no HX711 data"); return; }
    if (c == 't') {
      Serial.printf("# tare: keep the load still for %u readings...\n", AVG_N);
      startJob(Job::TARE, 0.0f);
    } else {
      const float mass = cmd.substring(1).toFloat();
      if (mass <= 0.0f) { Serial.println("# usage: c <mass in g>, e.g. c 500"); return; }
      if (!tareKnown) Serial.println("# note: no tare in this session - the stored/zero offset is used");
      Serial.printf("# calibrating with %.2f g: the mass must be on the cradle now, keep still...\n", mass);
      startJob(Job::CALIBRATE, mass);
    }
  } else if (c == 's') {
    selfCheck();
  } else if (c == 'p') {
    streaming = !streaming;
    Serial.println(streaming ? "# status line on" : "# status line paused");
  } else {
    printHelp();
  }
}

void loadNvs() {
  Preferences nvs;
  if (!nvs.begin(NVS_NAMESPACE, true)) { Serial.println("# NVS: no stored calibration, default scale (assumed)"); return; }
  if (nvs.isKey(NVS_KEY_SCALE)) { countsPerGram = nvs.getFloat(NVS_KEY_SCALE, countsPerGram); scaleKnown = true; }
  if (nvs.isKey(NVS_KEY_OFFSET)) { offsetCounts = nvs.getInt(NVS_KEY_OFFSET, 0); tareKnown = true; }
  nvs.end();
  Serial.printf("# NVS: scale %.3f counts/g (%s), offset %.0f (%s)\n", countsPerGram, scaleKnown ? "stored" : "default, assumed",
                offsetCounts, tareKnown ? "stored" : "none");
}

// ------------------------------------------------------------------ status line
void printStatus(uint32_t now) {
  Serial.printf("[%7.1f s] ", now / 1000.0f);

  if (hxSeen && now - hxLastMs <= HX_STALE_MS) {
    const float sd = hxSigmaCounts();
    const float grams = (float)((hxLastRaw - offsetCounts) / countsPerGram);
    Serial.printf("HX raw=%ld g=%+.2f%s sd=%.1fcnt/%.3fg(n=%u)", hxLastRaw, grams, (scaleKnown && tareKnown) ? "" : "*",
                  sd, sd / fabsf(countsPerGram), hxCount);
  } else {
    Serial.print("HX --no data--");
  }

  float a[3], tempC;
  const int intPin = digitalRead(PIN_IMU_INT);
  if (mpuAwake && readImu(a, tempC)) {
    const float mag = sqrtf(a[0] * a[0] + a[1] * a[1] + a[2] * a[2]);
    Serial.printf(" | ACC x=%+.3f y=%+.3f z=%+.3f |a|=%.3fg T=%.1fC INT=%d", a[0], a[1], a[2], mag, tempC, intPin);
    if (intPin && mpuLibOk) mpu.getMotionInterruptStatus();  // clear the latched motion interrupt
  } else {
    Serial.printf(" | MPU --no data-- INT=%d", intPin);
  }

  const int vin = digitalRead(PIN_VIN_DET);
  const float v = readSysVolts();
  if (vin == HIGH) Serial.printf(" | VIN_DET=1 CHARGER SYS=%.2fV (charge voltage, not rest)", v);
  else Serial.printf(" | VIN_DET=0 BATTERY SYS=%.2fV%s", v, v < VBAT_OPEN_V ? " (divider not connected?)" : "");
  Serial.println();
}

void setup() {
  Serial.begin(115200);
  const uint32_t t0 = millis();
  while (!Serial && millis() - t0 < SERIAL_WAIT_MS) {}

  pinMode(PIN_IMU_INT, INPUT_PULLDOWN);
  pinMode(PIN_VIN_DET, INPUT);
  analogSetPinAttenuation(PIN_SYS_SENSE, ADC_11db);
  Wire.begin(PIN_I2C_SDA, PIN_I2C_SCL, I2C_CLOCK_HZ);
  Wire.setTimeOut(I2C_TIMEOUT_MS);
  hx.begin(PIN_HX711_DOUT, PIN_HX711_SCK, true);

  Serial.println("# bench_trio - HX711 + MPU-6050 + TP4056 (VIN_DET, SYS sense)");
  loadNvs();
  selfCheck();
  printHelp();
}

void loop() {
  while (Serial.available()) {
    const char ch = Serial.read();
    if (ch == '\n' || ch == '\r') { handleCommand(line); line = ""; }
    else line += ch;
  }

  const uint32_t now = millis();
  if (hx.is_ready()) onHxSample(lround(hx.read()), now);  // read only when a conversion is waiting: never blocks

  if (job != Job::NONE && now - jobStartMs >= JOB_TIMEOUT_MS) {
    Serial.printf("# %s aborted: only %u of %u HX711 readings arrived\n", job == Job::TARE ? "tare" : "calibration", jobN, AVG_N);
    job = Job::NONE;
  }

  const int vin = digitalRead(PIN_VIN_DET);
  if (vin != lastVin) {
    if (lastVin >= 0) Serial.printf("# %lu ms: VIN_DET -> %s\n", (unsigned long)now, vin ? "HIGH (USB-C plugged in)" : "LOW (unplugged)");
    lastVin = vin;
  }

  if (streaming && now - lastStatusMs >= STATUS_PERIOD_MS) {
    lastStatusMs = now;
    printStatus(now);
  }
}
