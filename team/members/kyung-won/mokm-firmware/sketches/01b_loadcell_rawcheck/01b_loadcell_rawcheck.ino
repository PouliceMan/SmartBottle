// =====================================================================
//  01b_loadcell_rawcheck : 현재 배선(DT=GPIO7, SCK=GPIO10)용 로드셀 raw 확인 + 캘리브레이션
//  켜자마자 raw 값이 실시간으로 출력됩니다. 로드셀을 눌러 값이 변하는지 보세요.
//  (01 과 같은 명령 t, c, n, r, s, l, h. 보정값은 같은 NVS 에 저장)
//
//  순서 (시리얼 모니터 115200, '줄 바꿈' 설정)
//   1) 텀블러를 빼고 받침대(상판)만 올려둔 채  t  → 영점(offset)
//   2) 알고 있는 무게(예: 500g 물병, 100g 추)를 올리고  c 500  → 1g 당 count 계산
//   3) n  → 잡음 테스트 (100샘플). 목표: 표준편차 < 0.5g, 최대-최소 < 2g
//   4) 텀블러를 끼우고 들어 올린 채  r  로 값 확인 → 음수가 나와야 정상
//   5) s  → NVS 저장 (02, 06, 07 스케치가 이 값을 사용)
//
//  명령: t, c <g>, n, r, s, l, h      BOOT 버튼 = t 와 같음
//  ※ c 결과가 음수 count 면 A+/A- (보통 흰선/초록선)를 바꾸거나 그대로 써도 됨(부호만 반대)
// =====================================================================
// ---- 현재 실제 배선(rev Z, 진단 스케치로 확인됨) ----
#define PIN_HX711_DT   7
#define PIN_HX711_SCK  10
#define PIN_STATUS_LED 8     // 보드 내장 LED (LOW 에서 켜짐)
#define PIN_BOOT_BTN   9
inline void statusLed(bool on) { digitalWrite(PIN_STATUS_LED, on ? LOW : HIGH); }
inline bool bootPressed() { return digitalRead(PIN_BOOT_BTN) == LOW; }
#include "Hx711Lite.h"

Hx711Lite hx;
ScaleCal cal;
bool streaming = true;
int32_t baseRaw = 0; bool haveBase = false;
int32_t minRaw = INT32_MAX, maxRaw = INT32_MIN;
uint32_t sampleCount = 0, rateT0 = 0;

void help() {
  Serial.println(F("\n--- 명령 ---"));
  Serial.println(F(" t        : 영점 잡기 (텀블러 없이 받침대만)"));
  Serial.println(F(" c <g>    : 알고 있는 무게로 보정. 예) c 500"));
  Serial.println(F(" n        : 잡음 테스트 100샘플 (약 10초)"));
  Serial.println(F(" r        : 실시간 출력 on/off (시리얼 플로터 가능)"));
  Serial.println(F(" s / l    : NVS 저장 / 불러오기"));
  Serial.println(F(" z        : 기준(delta) 다시 잡기 / m : 최소·최대·변동폭 보기"));
  Serial.println(F(" h        : 도움말"));
}

void printCal() {
  Serial.printf("offset=%ld, countsPerGram=%.3f, %s\n", (long)cal.offset, cal.countsPerGram,
                cal.valid() ? "보정됨" : "아직 보정 안 됨");
}

void doTare() {
  double avg;
  Serial.println("영점 측정 중... (움직이지 마세요)");
  if (!hx.readAverage(20, avg)) { Serial.println("HX711 응답 없음 → DT/SCK 배선 확인"); return; }
  cal.offset = (int32_t)lround(avg);
  Serial.printf("영점 완료: offset = %ld\n", (long)cal.offset);
}

void doCalibrate(float grams) {
  if (grams <= 0) { Serial.println("예) c 500"); return; }
  double avg;
  Serial.printf("%.1fg 측정 중...\n", grams);
  if (!hx.readAverage(20, avg)) { Serial.println("HX711 응답 없음"); return; }
  double diff = avg - cal.offset;
  if (fabs(diff) < 100) { Serial.println("변화가 너무 작음 → 무게를 올렸는지, 로드셀 배선(E+/E-/A+/A-) 확인"); return; }
  cal.countsPerGram = diff / grams;
  Serial.printf("보정 완료: 1g = %.3f counts  (1kg·1mV/V 로드셀 이론값 ≈ 2,100. 훨씬 작으면 하중이 로드셀을 우회하는지 확인)\n", cal.countsPerGram);
  if (cal.countsPerGram < 0) Serial.println("  ※ 음수: 무게가 늘 때 값이 줄어드는 방향. 계산엔 문제없음");
}

void doNoiseTest() {
  if (!cal.valid()) { Serial.println("먼저 t, c 로 보정하세요"); return; }
  Serial.println("잡음 테스트 100샘플...");
  double mean = 0, m2 = 0, mn = 1e9, mx = -1e9;
  uint32_t t0 = millis();
  for (int i = 1; i <= 100; i++) {
    int32_t r;
    if (!hx.readRawBlocking(r)) { Serial.println("HX711 응답 없음"); return; }
    double g = cal.toGrams(r);
    double d = g - mean; mean += d / i; m2 += d * (g - mean);   // Welford 분산
    mn = min(mn, g); mx = max(mx, g);
  }
  double sd = sqrt(m2 / 99.0);
  float sps = 100000.0f / (millis() - t0);
  Serial.printf("평균 %.2fg | 표준편차 %.3fg | 최대-최소 %.2fg | 속도 %.1f SPS\n", mean, sd, mx - mn, sps);
  Serial.printf("판정: %s  (목표: 표준편차<0.5g, p-p<2g)\n", (sd < 0.5 && (mx - mn) < 2.0) ? "통과" : "개선 필요");
  Serial.printf("권장 drinkMinG ≥ %.1fg (표준편차의 10배 이상이면 안전)\n", max(5.0, sd * 10));
  if (sps < 15) Serial.println("※ 10SPS 모듈입니다. (RATE 핀을 VCC 로 바꾸면 80SPS 지만 잡음 증가)");
}

void setup() {
  Serial.begin(115200);
  delay(1500);
  pinMode(PIN_STATUS_LED, OUTPUT);
  pinMode(PIN_BOOT_BTN, INPUT_PULLUP);
  Serial.println(F("핀: DT=GPIO7, SCK=GPIO10"));
  hx.begin(PIN_HX711_DT, PIN_HX711_SCK);
  Serial.println("\n=== 01 Load cell calibration ===");
  if (cal.load()) { Serial.print("저장된 값 불러옴: "); printCal(); }
  else Serial.println("저장된 보정값 없음");
  help();
  rateT0 = millis();
}

void loop() {
  if (Serial.available()) {
    String line = Serial.readStringUntil('\n');
    line.trim();
    char cmd = line.length() ? line[0] : 0;
    switch (cmd) {
      case 't': doTare(); haveBase = false; break;
      case 'z': haveBase = false; minRaw = INT32_MAX; maxRaw = INT32_MIN; Serial.println("기준(delta)·최소/최대 초기화"); break;
      case 'm': Serial.printf("최소 %ld, 최대 %ld, 변동폭 %ld\n", (long)minRaw, (long)maxRaw, (long)(maxRaw - minRaw)); break;
      case 'c': doCalibrate(line.substring(1).toFloat()); break;
      case 'n': doNoiseTest(); break;
      case 'r': streaming = !streaming; Serial.printf("실시간 출력 %s\n", streaming ? "ON" : "OFF"); break;
      case 's': cal.save(); Serial.print("저장됨: "); printCal(); break;
      case 'l': cal.load(); printCal(); break;
      case 'h': help(); break;
      default: break;
    }
  }

  static bool lastBtn = false;
  bool b = bootPressed();
  if (b && !lastBtn) doTare();
  lastBtn = b;

  if (hx.isReady()) {
    int32_t raw = hx.readRaw();
    sampleCount++;
    statusLed(sampleCount % 10 == 0);
    if (streaming) {
      // 시리얼 플로터 형식: 이름:값
      if (!haveBase) { baseRaw = raw; haveBase = true; }
      minRaw = min(minRaw, raw); maxRaw = max(maxRaw, raw);
      if (cal.valid()) Serial.printf("raw:%ld delta:%ld grams:%.2f\n", (long)raw, (long)(raw - baseRaw), cal.toGrams(raw));
      else             Serial.printf("raw:%ld delta:%ld\n", (long)raw, (long)(raw - baseRaw));
    }
  }
}
