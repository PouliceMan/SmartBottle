#pragma once
#include <Arduino.h>
// =====================================================================
//  WeightFilter : 로드셀 값 정리 (빌드 순서 2단계 "Reading filter")
//
//  1) 중앙값(5개)  : 책상 충격 같은 한두 샘플짜리 튐(spike) 제거
//  2) EMA          : 남은 잡음을 부드럽게 (alpha 가 클수록 빠르게 반응)
//                    단, 중앙값이 snapG 이상 크게 바뀌면(들기/내려놓기) EMA 를 건너뛰고 바로 따라감
//  3) 안정 판정     : 값이 ±bandG 안에 stableMs 동안 머물면 '안정'
//                    → 수업의 스위치 디바운싱을 아날로그 값에 적용한 것
//  4) stableValue  : 최근 10개 중앙값의 평균 (EMA 지연 오차 없이 정밀한 값)
//
//  시뮬레이터(web)의 WeightFilter 와 같은 로직입니다.
// =====================================================================
class WeightFilter {
public:
  float    bandG    = 2.0f;    // 안정 판정 허용 폭 (±g)
  uint32_t stableMs = 2000;    // 이 시간 동안 폭 안에 있어야 안정
  float    emaAlpha = 0.35f;   // 10SPS 기준 시정수 약 0.25초
  float    snapG    = 20.0f;   // 큰 계단 변화는 즉시 반영 (내려놓은 뒤 안정까지 시간 단축)

  void reset() { _n = 0; _mi = 0; _mc = 0; _ri = 0; _rc = 0; _init = false; }

  // 새 샘플(g)을 넣고 필터 값을 돌려줌
  float update(float grams, uint32_t nowMs) {
    _med[_mi] = grams; _mi = (_mi + 1) % 5; if (_mc < 5) _mc++;
    float m = median();

    if (_n == 0 || fabsf(m - _filt) > snapG) _filt = m;
    else _filt += emaAlpha * (m - _filt);
    _n++;

    _recent[_ri] = m; _ri = (_ri + 1) % 10; if (_rc < 10) _rc++;

    if (!_init || fabsf(_filt - _anchor) > bandG) {   // 폭을 벗어나면 타이머 재시작
      _anchor = _filt;
      _windowStart = nowMs;
      _init = true;
    }
    return _filt;
  }

  float value() const { return _filt; }
  bool  isStable(uint32_t nowMs) const { return _init && (nowMs - _windowStart) >= stableMs; }
  uint32_t stableForMs(uint32_t nowMs) const { return _init ? nowMs - _windowStart : 0; }

  float stableValue() const {
    if (_rc == 0) return _filt;
    float s = 0; for (uint8_t i = 0; i < _rc; i++) s += _recent[i];
    return s / _rc;
  }

private:
  float median() const {
    float t[5];
    for (uint8_t i = 0; i < _mc; i++) t[i] = _med[i];
    for (uint8_t i = 1; i < _mc; i++) {          // 삽입 정렬 (5개라 충분)
      float k = t[i]; int8_t j = i - 1;
      while (j >= 0 && t[j] > k) { t[j + 1] = t[j]; j--; }
      t[j + 1] = k;
    }
    return t[_mc / 2];
  }

  float _med[5] = {0}, _recent[10] = {0};
  uint8_t _mi = 0, _mc = 0, _ri = 0, _rc = 0;
  float _filt = 0, _anchor = 0;
  uint32_t _n = 0, _windowStart = 0;
  bool _init = false;
};
