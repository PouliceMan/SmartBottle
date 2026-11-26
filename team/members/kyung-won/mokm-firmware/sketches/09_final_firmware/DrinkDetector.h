#pragma once
#include <Arduino.h>
#include "MotionSense.h"
// =====================================================================
//  DrinkDetector : 물 섭취 감지 + "마지막으로 마신 뒤 경과 시간" 타이머
//  (빌드 순서 3단계 "Drink detection". 하드웨어와 무관한 순수 로직)
//
//  무게 부호 (영점 = 텀블러 없는 받침대):
//    책상 위 + 텀블러   →  + (텀블러 + 물)
//    들어올림           →  − (병에 부착형: 하판이 로드셀에 매달림) / ≈0 (스탠드형: 받침대만 남음)
//    ※ 들어올림 판정은 liftThresholdG 로 정함: 부착형 −30, 스탠드형 +30 (06 스케치가 +30 으로 설정)
//
//  상태 흐름
//    INIT ──안정──▶ ON_DESK ──값 변화──▶ DISTURBED ──안정──▶ 평가 ▶ ON_DESK
//                     │                    │
//                     └──음수──▶ LIFTED ◀──┘
//                                 │ 양수로 복귀
//                                 ▼
//                              SETTLING ──정지+안정──▶ 평가 ▶ ON_DESK
//
//  평가(evaluate): 새 안정 무게 − 기준 무게(baseline)
//    ≤ −drinkMinG                    → DRANK  (붓기 의심이면 POURED)
//    IMU 가 마시는 자세 확인 + ≤ −smallSipG → DRANK (작은 한 모금)
//    ≥ +refillMinG                   → REFILL (들고 있는 동안 마시는 자세가 있었다면 마신 것도 인정)
//    그 외                           → NO_CHANGE (IMU 로 임시 리셋했던 타이머는 되돌림)
//
//  시뮬레이터(web)의 DrinkDetector 와 같은 로직입니다.
// =====================================================================

enum class BState : uint8_t { INIT, ON_DESK, DISTURBED, LIFTED, SETTLING };
enum class DEvt : uint8_t {
  READY, LIFT, PUTDOWN, DRANK, SIP_IMU, SIP_REVERTED, REFILL, POURED,
  NO_CHANGE, PRESS, EMPTY, NOT_EMPTY, SNOOZE, REMIND
};

struct DrinkEvent { DEvt type; float grams; uint32_t ms; };

struct DetectorConfig {
  float    liftThresholdG = -30;   // 이보다 작으면 '들어올림' (스탠드형은 +30 으로 설정)
  float    liftHystG      = 10;    // 내려놓음 판정 히스테리시스
  float    disturbG       = 6;     // baseline 에서 이만큼 벗어나면 '건드림'
  float    drinkMinG      = 10;    // 이 이상 줄면 마심 (≈10ml)
  float    smallSipG      = 4;     // IMU 가 마시는 자세를 봤다면 이만큼만 줄어도 마심
  float    refillMinG     = 20;    // 이 이상 늘면 리필
  float    maxSipG        = 300;   // 한 번에 이보다 많이 줄면 '버림'으로 간주
  float    pourMinG       = 150;   // 거꾸로 든 자세 + 이 이상 줄면 '버림'
  float    pressG         = 150;   // baseline 보다 이만큼 무거우면 '뚜껑 누름'(무시)
  float    driftMaxG      = 3;     // 이 범위의 느린 변화는 크리프/증발 → baseline 천천히 추적
  float    driftAlpha     = 0.02f;
  float    emptyMarginG   = 15;    // 빈 텀블러 무게 + 이 값 이하 → EMPTY
  float    settleMaxTilt  = 10;    // 이보다 기울어져 있으면 평가 보류 (경사면)
  uint32_t putdownHoldMs  = 500;   // '내려놓음' 조건이 이만큼 유지돼야 인정 (필터 지연·뒤집힘 오판 방지)
  uint32_t remindMs       = 60UL * 60UL * 1000UL;   // 알림까지 시간
  uint32_t snoozeMs       = 10UL * 60UL * 1000UL;   // snooze() (06 등 예전 방식): 지금부터 고정 시간
  uint32_t snoozeStepMs   = 30UL * 60UL * 1000UL;   // snoozeMore(): 누를 때마다 끝나는 시각을 이만큼 뒤로
  uint8_t  snoozeMaxSteps = 3;                      // snoozeMore(): 처음 누른 때부터 최대 3단계(= 90분)
  bool     imuGestureResetsTimer = true;            // 들고 마시는 자세 → 즉시 타이머 리셋(임시)
};

class DrinkDetector {
public:
  DetectorConfig cfg;

  void begin(uint32_t now) { _lastDrinkMs = now; _state = BState::INIT; }

  // HX711 새 샘플마다 호출 (10Hz). m 은 IMU 없으면 nullptr
  void update(uint32_t now, float w, bool stable, float stableW, const MotionState *m) {
    const bool imu = (m != nullptr) && m->ok;
    const bool liftedReading = w < cfg.liftThresholdG;
    _lastW = w;

    switch (_state) {
      case BState::INIT:
        if (liftedReading) enterLift(now);
        else if (stable) { evaluate(now, stableW); _state = BState::ON_DESK; }
        break;

      case BState::ON_DESK:
        if (liftedReading) enterLift(now);
        else if (fabsf(w - _baseline) > cfg.disturbG) { _state = BState::DISTURBED; _pressed = false; }
        else if (stable && fabsf(stableW - _baseline) <= cfg.driftMaxG)
          _baseline += (stableW - _baseline) * cfg.driftAlpha;   // 느린 드리프트 추적
        break;

      case BState::DISTURBED:
        if (liftedReading) { enterLift(now); break; }
        if (!_pressed && w > _baseline + cfg.pressG) { _pressed = true; push(DEvt::PRESS, w - _baseline, now); }
        if (stable && settleOk(m)) { evaluate(now, stableW); _state = BState::ON_DESK; }
        break;

      case BState::LIFTED:
        trackGesture(now, m);
        // 거꾸로 들면 공중에서도 양수가 나올 수 있으므로 IMU 가 있으면 '세워진 자세'도 확인
        if (w > cfg.liftThresholdG + cfg.liftHystG && (!imu || m->tiltDeg < 30)) {
          if (_upSince == 0) _upSince = now ? now : 1;
          if (now - _upSince >= cfg.putdownHoldMs) {
            _state = BState::SETTLING;
            _upSince = 0;
            push(DEvt::PUTDOWN, 0, now);
          }
        } else {
          _upSince = 0;
        }
        break;

      case BState::SETTLING:
        if (liftedReading) { _state = BState::LIFTED; _upSince = 0; break; }
        if (stable && settleOk(m)) { evaluate(now, stableW); _state = BState::ON_DESK; }
        break;
    }

    // 알림 시작 순간 이벤트 1회
    bool rem = reminderActive(now);
    if (rem && !_remindFired) push(DEvt::REMIND, 0, now);
    _remindFired = rem;
  }

  void snooze(uint32_t now) { _snoozeUntil = now + cfg.snoozeMs; _snoozeLevel = 0; push(DEvt::SNOOZE, 0, now); }

  // 단계식 스누즈 (09, 2026-11-26): 스누즈가 아닐 때 누르면 1단계 = 지금부터 30분.
  // 스누즈 중에 또 누르면 처음 누른 시각 기준으로 30분씩 더 (최대 snoozeMaxSteps 단계 = 90분).
  // 최대에서 또 누르면 그대로 유지. 마시면(DRANK) 풀리고 단계도 0 으로.
  // 돌려주는 값 = 현재 단계(1~max). SNOOZE 이벤트의 grams 칸에는 스누즈 총 길이(분)를 넣음.
  uint8_t snoozeMore(uint32_t now) {
    if (!snoozed(now) || _snoozeLevel == 0) { _snoozeStartMs = now; _snoozeLevel = 1; }
    else if (_snoozeLevel < cfg.snoozeMaxSteps) _snoozeLevel++;
    _snoozeUntil = _snoozeStartMs + (uint32_t)_snoozeLevel * cfg.snoozeStepMs;
    if (_snoozeUntil == 0) _snoozeUntil = 1;
    push(DEvt::SNOOZE, (float)_snoozeLevel * cfg.snoozeStepMs / 60000.0f, now);
    return _snoozeLevel;
  }
  uint8_t snoozeLevel(uint32_t now) const { return snoozed(now) ? _snoozeLevel : 0; }
  void setEmptyWeight(float g) { _emptyG = g; checkEmpty(0); }
  void resetToday() { _todayMl = 0; }

  // ---- 조회 ----
  BState   state()        const { return _state; }
  float    baseline()     const { return _baseline; }
  bool     hasBaseline()  const { return _hasBaseline; }
  float    todayMl()      const { return _todayMl; }
  bool     isEmpty()      const { return _isEmpty; }
  bool     isLifted()     const { return _state == BState::LIFTED; }
  uint32_t lastDrinkMs()  const { return _lastDrinkMs; }
  uint32_t elapsedMs(uint32_t now) const { return now - _lastDrinkMs; }
  float    progress(uint32_t now)  const { return (float)elapsedMs(now) / (float)cfg.remindMs; }
  bool     snoozed(uint32_t now)   const { return _snoozeUntil != 0 && (int32_t)(_snoozeUntil - now) > 0; }
  uint32_t snoozeLeftMs(uint32_t now) const { return snoozed(now) ? (uint32_t)(_snoozeUntil - now) : 0; }
  bool     reminderActive(uint32_t now) const { return elapsedMs(now) >= cfg.remindMs && !snoozed(now); }

  bool pollEvent(DrinkEvent &e) {
    if (_qHead == _qTail) return false;
    e = _q[_qTail]; _qTail = (_qTail + 1) % Q; return true;
  }

  static const char *name(DEvt t) {
    static const char *n[] = {"READY", "LIFT", "PUTDOWN", "DRANK", "SIP_IMU", "SIP_REVERTED", "REFILL",
                              "POURED", "NO_CHANGE", "PRESS", "EMPTY", "NOT_EMPTY", "SNOOZE", "REMIND"};
    return n[(uint8_t)t];
  }
  static const char *name(BState s) {
    static const char *n[] = {"INIT", "ON_DESK", "DISTURBED", "LIFTED", "SETTLING"};
    return n[(uint8_t)s];
  }

private:
  bool settleOk(const MotionState *m) const {
    if (m == nullptr || !m->ok) return true;
    return m->still && m->tiltDeg < cfg.settleMaxTilt;
  }

  void enterLift(uint32_t now) {
    _state = BState::LIFTED;
    _upSince = 0;
    _sawDrinkPose = _sawInverted = _prevPose = false;
    _provisional = false;
    push(DEvt::LIFT, 0, now);
  }

  void trackGesture(uint32_t now, const MotionState *m) {
    if (m == nullptr || !m->ok) return;
    if (m->drinkPose && !_prevPose) {               // 마시는 자세 시작(상승 에지)
      _sawDrinkPose = true;
      if (cfg.imuGestureResetsTimer) {
        if (!_provisional) { _prevLastDrinkMs = _lastDrinkMs; _provisional = true; }
        _lastDrinkMs = now; _snoozeUntil = 0; _snoozeLevel = 0;
        push(DEvt::SIP_IMU, 0, now);
      }
    }
    if (m->drinkPose) _drinkPoseMs = now;           // 마지막으로 마시는 자세였던 시각
    if (m->inverted) _sawInverted = true;
    _prevPose = m->drinkPose;
  }

  void evaluate(uint32_t now, float newW) {
    if (!_hasBaseline) {
      _baseline = newW; _hasBaseline = true;
      push(DEvt::READY, newW, now);
      checkEmpty(now);
      return;
    }
    float delta = newW - _baseline;
    bool drank = false;

    if (delta <= -cfg.drinkMinG || (_sawDrinkPose && delta <= -cfg.smallSipG)) {
      float amt = -delta;
      if ((_sawInverted && amt >= cfg.pourMinG) || amt >= cfg.maxSipG) {
        push(DEvt::POURED, amt, now);
      } else {
        _todayMl += amt;
        _lastDrinkMs = _sawDrinkPose ? _drinkPoseMs : now;
        _snoozeUntil = 0; _snoozeLevel = 0;
        drank = true;
        push(DEvt::DRANK, amt, now);
      }
    } else if (delta >= cfg.refillMinG) {
      push(DEvt::REFILL, delta, now);
      if (_sawDrinkPose) { _lastDrinkMs = _drinkPoseMs; drank = true; }   // 정수기에서 마시고 채워온 경우
    } else {
      push(DEvt::NO_CHANGE, delta, now);
    }

    if (_provisional && !drank) {                    // IMU 로 임시 리셋했는데 무게 근거가 없으면 되돌림
      _lastDrinkMs = _prevLastDrinkMs;
      push(DEvt::SIP_REVERTED, 0, now);
    }
    _provisional = false;
    _sawDrinkPose = _sawInverted = false;
    _baseline = newW;
    checkEmpty(now);
  }

  void checkEmpty(uint32_t now) {
    if (_emptyG < 0 || !_hasBaseline) { _isEmpty = false; return; }
    bool e = _baseline <= _emptyG + cfg.emptyMarginG;
    if (e != _isEmpty) push(e ? DEvt::EMPTY : DEvt::NOT_EMPTY, _baseline, now);
    _isEmpty = e;
  }

  void push(DEvt t, float g, uint32_t now) {
    uint8_t next = (_qHead + 1) % Q;
    if (next == _qTail) _qTail = (_qTail + 1) % Q;   // 가득 차면 가장 오래된 것 버림
    _q[_qHead] = {t, g, now}; _qHead = next;
  }

  static const uint8_t Q = 16;
  DrinkEvent _q[Q];
  uint8_t _qHead = 0, _qTail = 0;

  BState _state = BState::INIT;
  float _baseline = 0, _todayMl = 0, _emptyG = -1, _lastW = 0;
  bool _hasBaseline = false, _isEmpty = false, _pressed = false, _remindFired = false;
  bool _sawDrinkPose = false, _sawInverted = false, _prevPose = false, _provisional = false;
  uint32_t _lastDrinkMs = 0, _prevLastDrinkMs = 0, _drinkPoseMs = 0, _snoozeUntil = 0, _upSince = 0, _snoozeStartMs = 0;
  uint8_t _snoozeLevel = 0;
};
