#pragma once
#include <Arduino.h>
// =====================================================================
//  Hx711Lite : 라이브러리 없이 쓰는 최소 HX711 드라이버 (채널 A, Gain 128)
//
//  왜 직접 만들었나?
//  - 라이브러리 매니저에 "HX711" 이 두 종류(bogde / RobTillaart)라 API 가 달라 헷갈림
//  - 블로킹 없이 isReady() 로 확인 후 읽는 구조라 millis() 멀티태스킹과 잘 맞음
//
//  HX711 프로토콜 요약 (데이터시트)
//  - DOUT 이 LOW 가 되면 변환 완료 (10SPS 모듈이면 약 100ms 마다)
//  - SCK 펄스 24번 → 24비트 2의 보수 데이터, MSB 먼저
//  - 25번째 펄스 = 다음 변환을 채널 A / Gain 128 로 설정
//  - SCK 를 60us 이상 HIGH 로 두면 power-down. 그래서 읽는 동안 인터럽트 차단
// =====================================================================
class Hx711Lite {
public:
  void begin(uint8_t dtPin, uint8_t sckPin) {
    _dt = dtPin; _sck = sckPin;
    pinMode(_dt, INPUT);
    pinMode(_sck, OUTPUT);
    digitalWrite(_sck, LOW);
  }

  bool isReady() const { return digitalRead(_dt) == LOW; }

  // isReady() 가 true 일 때만 호출할 것
  int32_t readRaw() {
    uint32_t v = 0;
    noInterrupts();
    for (uint8_t i = 0; i < 24; i++) {
      digitalWrite(_sck, HIGH);
      delayMicroseconds(1);
      v = (v << 1) | (digitalRead(_dt) ? 1u : 0u);
      digitalWrite(_sck, LOW);
      delayMicroseconds(1);
    }
    digitalWrite(_sck, HIGH);          // 25번째 펄스: 채널 A, Gain 128
    delayMicroseconds(1);
    digitalWrite(_sck, LOW);
    delayMicroseconds(1);
    interrupts();
    if (v & 0x800000UL) v |= 0xFF000000UL;   // 24비트 부호 확장
    return (int32_t)v;
  }

  // 캘리브레이션 같은 곳에서만 쓰는 블로킹 읽기
  bool readRawBlocking(int32_t &out, uint32_t timeoutMs = 600) {
    uint32_t t0 = millis();
    while (!isReady()) {
      if (millis() - t0 > timeoutMs) return false;
      delay(1);
    }
    out = readRaw();
    return true;
  }

  // n개 평균 (블로킹). 실패하면 false
  bool readAverage(uint16_t n, double &avg, uint32_t timeoutPerSampleMs = 600) {
    double sum = 0;
    for (uint16_t i = 0; i < n; i++) {
      int32_t r;
      if (!readRawBlocking(r, timeoutPerSampleMs)) return false;
      sum += r;
    }
    avg = sum / n;
    return true;
  }

  // SCK HIGH 유지 → 약 1uA 절전.  powerUp() 후 첫 값은 ~400ms 뒤(10SPS)
  void powerDown() { digitalWrite(_sck, LOW); digitalWrite(_sck, HIGH); delayMicroseconds(80); }
  void powerUp()   { digitalWrite(_sck, LOW); }

private:
  uint8_t _dt = 255, _sck = 255;
};

// ---------------------------------------------------------------------
//  캘리브레이션 값 (NVS = Preferences 에 저장)
//  grams = (raw - offset) / countsPerGram
// ---------------------------------------------------------------------
#include <Preferences.h>

struct ScaleCal {
  int32_t offset = 0;          // 빈 받침대(텀블러 없음) 상태의 raw 평균
  float   countsPerGram = 0;   // 1g 당 raw 변화량 (음수면 배선 A+/A- 반대)
  float   emptyBottleG = -1;   // 빈 텀블러 무게 (06 에서 설정, -1 = 미설정)
  bool    valid() const { return countsPerGram != 0; }
  float   toGrams(int32_t raw) const { return valid() ? (raw - offset) / countsPerGram : 0; }

  bool load() {
    Preferences p;
    if (!p.begin("mokm", true)) return false;
    offset        = p.getInt("offset", 0);
    countsPerGram = p.getFloat("cpg", 0);
    emptyBottleG  = p.getFloat("emptyG", -1);
    p.end();
    return valid();
  }
  void save() const {
    Preferences p;
    p.begin("mokm", false);
    p.putInt("offset", offset);
    p.putFloat("cpg", countsPerGram);
    p.putFloat("emptyG", emptyBottleG);
    p.end();
  }
};
