#pragma once
#include <Arduino.h>
#include <Wire.h>
#include <Adafruit_MPU6050.h>
#include <Preferences.h>
// =====================================================================
//  MotionSense : MPU-6050 으로 "병이 지금 어떤 상태인가" 를 판단
//
//  이 기기는 텀블러 바닥에 고정되어 함께 들리므로, 가속도계가 곧 '병의 자세'입니다.
//   - still     : 책상 위에서 정지 (무게를 믿어도 되는 순간)
//   - tiltDeg   : 기준 자세(책상 위) 대비 기울기. 장착 방향과 무관하게 동작
//   - drinkPose : 들고 기울여 마시는 자세 (tilt > drinkDeg 가 drinkHoldMs 이상)
//   - inverted  : 거꾸로 붓는 자세 (tilt > pourDeg 가 pourHoldMs 이상)
//   - doubleTap : 책상 위에서 기기를 톡톡 두 번 → 알림 스누즈 등 입력 장치로 활용
//
//  ※ 임계값은 03_mpu6050_motion 스케치의 시리얼 플로터로 실측 후 조정하세요.
// =====================================================================
struct MotionState {
  bool  ok        = false;
  float tiltDeg   = 0;
  float gyroDps   = 0;
  float accG      = 1;
  float tapDevG   = 0;      // 가속도 크기의 순간 변화 (탭 감지용)
  bool  still     = false;
  bool  level     = false;
  bool  drinkPose = false;
  bool  inverted  = false;
  uint32_t lastMotionMs = 0;
};

class MotionSense {
public:
  // ---- 튜닝 파라미터 ----
  float    levelDeg     = 8;      // 이 각도 미만이면 '수평'(책상 위)
  float    drinkDeg     = 45;     // 마시는 자세 기울기
  float    pourDeg      = 115;    // 붓는(거꾸로) 자세 기울기
  float    stillGyroDps = 5;      // 정지 판정 각속도
  float    stillAccDevG = 0.05f;  // 정지 판정 가속도 변화
  uint32_t stillMs      = 400;
  uint32_t drinkHoldMs  = 600;
  uint32_t pourHoldMs   = 1500;
  float    tapG         = 0.30f;  // 탭으로 볼 순간 가속 변화
  uint16_t tapMaxMs     = 80;     // 탭 1회 최대 지속시간
  uint16_t tapGapMinMs  = 90;     // 두 탭 사이 최소 간격
  uint16_t tapGapMaxMs  = 500;    // 두 탭 사이 최대 간격

  bool begin(TwoWire &wire = Wire, uint8_t addr = 0x68) {
    if (!_mpu.begin(addr, &wire)) { _s.ok = false; return false; }
    _mpu.setAccelerometerRange(MPU6050_RANGE_8_G);
    _mpu.setGyroRange(MPU6050_RANGE_500_DEG);
    _mpu.setFilterBandwidth(MPU6050_BAND_94_HZ);
    _s.ok = true;
    if (loadReference()) calibrateGyro();   // 저장된 수평 기준이 있으면 자이로만 보정
    else calibrate(false);                  // 없으면 지금 자세를 기준으로 (저장은 안 함)
    return true;
  }

  // 책상 위에 가만히 둔 상태에서 호출: 기준 자세 + 자이로 bias 측정
  bool calibrate(bool saveToNvs) {
    if (!_s.ok) return false;
    double ax = 0, ay = 0, az = 0, gx = 0, gy = 0, gz = 0, a2 = 0;
    const int N = 120;
    for (int i = 0; i < N; i++) {
      sensors_event_t a, g, t;
      _mpu.getEvent(&a, &g, &t);
      float x = a.acceleration.x / G, y = a.acceleration.y / G, z = a.acceleration.z / G;
      ax += x; ay += y; az += z; a2 += x * x + y * y + z * z;
      gx += g.gyro.x * RAD2DEG; gy += g.gyro.y * RAD2DEG; gz += g.gyro.z * RAD2DEG;
      delay(4);
    }
    ax /= N; ay /= N; az /= N;
    double meanMag = sqrt(ax * ax + ay * ay + az * az);
    double var = a2 / N - meanMag * meanMag;          // 움직였으면 분산이 큼
    if (var > 0.0025) return false;                   // (0.05g)^2
    _ref[0] = ax; _ref[1] = ay; _ref[2] = az;
    _lp[0] = ax;  _lp[1] = ay;  _lp[2] = az;
    _bias[0] = gx / N; _bias[1] = gy / N; _bias[2] = gz / N;
    _accSlow = meanMag;
    _refValid = true;
    if (saveToNvs) saveReference();
    return true;
  }

  bool calibrateGyro() {
    double gx = 0, gy = 0, gz = 0;
    for (int i = 0; i < 100; i++) {
      sensors_event_t a, g, t;
      _mpu.getEvent(&a, &g, &t);
      gx += g.gyro.x * RAD2DEG; gy += g.gyro.y * RAD2DEG; gz += g.gyro.z * RAD2DEG;
      if (i == 0) { _lp[0] = a.acceleration.x / G; _lp[1] = a.acceleration.y / G; _lp[2] = a.acceleration.z / G; }
      delay(4);
    }
    _bias[0] = gx / 100; _bias[1] = gy / 100; _bias[2] = gz / 100;
    return true;
  }

  // 약 100Hz 로 호출 권장
  const MotionState &update(uint32_t now) {
    if (!_s.ok) return _s;
    sensors_event_t a, g, t;
    _mpu.getEvent(&a, &g, &t);
    _ax = a.acceleration.x / G; _ay = a.acceleration.y / G; _az = a.acceleration.z / G;
    float gx = g.gyro.x * RAD2DEG - _bias[0];
    float gy = g.gyro.y * RAD2DEG - _bias[1];
    float gz = g.gyro.z * RAD2DEG - _bias[2];

    _s.accG    = sqrtf(_ax * _ax + _ay * _ay + _az * _az);
    _s.gyroDps = sqrtf(gx * gx + gy * gy + gz * gz);

    // 기울기: 저역통과한 중력 벡터와 기준 벡터 사이의 각
    const float k = 0.15f;
    _lp[0] += k * (_ax - _lp[0]); _lp[1] += k * (_ay - _lp[1]); _lp[2] += k * (_az - _lp[2]);
    float dot = _lp[0] * _ref[0] + _lp[1] * _ref[1] + _lp[2] * _ref[2];
    float n1 = sqrtf(_lp[0] * _lp[0] + _lp[1] * _lp[1] + _lp[2] * _lp[2]);
    float n2 = sqrtf(_ref[0] * _ref[0] + _ref[1] * _ref[1] + _ref[2] * _ref[2]);
    float c = (n1 > 0 && n2 > 0) ? dot / (n1 * n2) : 1;
    c = constrain(c, -1.0f, 1.0f);
    _s.tiltDeg = acosf(c) * RAD2DEG;
    _s.level   = _s.tiltDeg < levelDeg;

    // 정지 판정
    // 기준은 1g 가 아니라 '이 모듈이 가만히 있을 때 측정한 가속도 크기'(n2). 저가 모듈은 정지 상태에서도 1.05~1.07g 로 읽힘
    bool moving = (_s.gyroDps > stillGyroDps) || (fabsf(_s.accG - n2) > stillAccDevG);
    if (moving) _s.lastMotionMs = now;
    _s.still = (now - _s.lastMotionMs) >= stillMs;

    // 마시는 자세 / 붓는 자세 (히스테리시스 10도)
    holdDetect(_s.tiltDeg > drinkDeg, _s.tiltDeg < drinkDeg - 10, now, _drinkStart, drinkHoldMs, _s.drinkPose);
    holdDetect(_s.tiltDeg > pourDeg,  _s.tiltDeg < pourDeg - 10,  now, _pourStart,  pourHoldMs,  _s.inverted);

    // 더블탭: 책상 위(수평)에서 짧고 날카로운 가속 변화 2번
    _accSlow += 0.05f * (_s.accG - _accSlow);
    _s.tapDevG = fabsf(_s.accG - _accSlow);
    if (_s.level) detectTap(now);
    return _s;
  }

  const MotionState &state() const { return _s; }
  bool hasReference() const { return _refValid; }
  bool consumeDoubleTap() { bool d = _doubleTap; _doubleTap = false; return d; }
  float ax() const { return _ax; }
  float ay() const { return _ay; }
  float az() const { return _az; }

  // ---- 저전력 / 깨우기 (07_power_test 에서 사용) ----
  // thrLsb: 1 LSB = 2mg,  durMs: 1 LSB = 1ms.  INT 는 active HIGH + latch
  void enableMotionInterrupt(uint8_t thrLsb = 15, uint8_t durMs = 20) {
    _mpu.setHighPassFilter(MPU6050_HIGHPASS_0_63_HZ);   // 모션 검출 경로에만 적용 (데이터 값엔 영향 없음)
    _mpu.setMotionDetectionThreshold(thrLsb);
    _mpu.setMotionDetectionDuration(durMs);
    _mpu.setInterruptPinLatch(true);
    _mpu.setInterruptPinPolarity(false);               // false = active HIGH
    _mpu.setMotionInterrupt(true);
  }
  bool clearMotionInterrupt() { return _mpu.getMotionInterruptStatus(); }
  // 자이로/온도센서 대기 → 가속도계만 (데이터시트상 약 3.9mA → 0.5mA 수준)
  void accelOnlyMode(bool on) {
    _mpu.setGyroStandby(on, on, on);
    _mpu.setTemperatureStandby(on);
  }
  Adafruit_MPU6050 &raw() { return _mpu; }

private:
  static constexpr float G = 9.80665f;
  static constexpr float RAD2DEG = 57.29578f;

  static void holdDetect(bool enterCond, bool exitCond, uint32_t now, uint32_t &start,
                         uint32_t holdMs, bool &flag) {
    if (enterCond) {
      if (start == 0) start = now ? now : 1;
      if (now - start >= holdMs) flag = true;
    } else if (exitCond) {
      start = 0; flag = false;
    }
  }

  void detectTap(uint32_t now) {
    if (!_inTap && _s.tapDevG > tapG) { _inTap = true; _tapStart = now; }
    else if (_inTap && _s.tapDevG < tapG * 0.5f) {
      _inTap = false;
      if (now - _tapStart <= tapMaxMs) {
        uint32_t gap = now - _lastTap;
        if (_lastTap != 0 && gap >= tapGapMinMs && gap <= tapGapMaxMs) { _doubleTap = true; _lastTap = 0; }
        else _lastTap = now;
      }
    } else if (_inTap && now - _tapStart > (uint32_t)tapMaxMs * 3) {
      _inTap = false;   // 길게 이어지는 흔들림은 탭이 아님
    }
    if (_lastTap != 0 && now - _lastTap > tapGapMaxMs) _lastTap = 0;
  }

  bool loadReference() {
    Preferences p;
    if (!p.begin("mokm", true)) return false;
    bool has = p.isKey("refx");
    if (has) { _ref[0] = p.getFloat("refx", 0); _ref[1] = p.getFloat("refy", 0); _ref[2] = p.getFloat("refz", 1); }
    p.end();
    if (has) { _lp[0] = _ref[0]; _lp[1] = _ref[1]; _lp[2] = _ref[2]; _refValid = true; }
    return has;
  }
  void saveReference() {
    Preferences p;
    p.begin("mokm", false);
    p.putFloat("refx", _ref[0]); p.putFloat("refy", _ref[1]); p.putFloat("refz", _ref[2]);
    p.end();
  }

  Adafruit_MPU6050 _mpu;
  MotionState _s;
  float _ref[3] = {0, 0, 1}, _lp[3] = {0, 0, 1}, _bias[3] = {0, 0, 0};
  float _ax = 0, _ay = 0, _az = 1, _accSlow = 1;
  uint32_t _drinkStart = 0, _pourStart = 0, _tapStart = 0, _lastTap = 0;
  bool _inTap = false, _doubleTap = false, _refValid = false;
};
