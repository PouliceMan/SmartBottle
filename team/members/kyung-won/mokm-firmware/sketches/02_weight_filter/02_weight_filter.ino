// =====================================================================
//  02_weight_filter : 필터 + 안정 판정 + 상태 분류 (빌드 순서 2단계)
//  - 01 에서 저장한 보정값을 사용
//  - 시리얼 플로터(Tools > Serial Plotter)로 raw / 필터값 / 안정 여부를 같이 보면서
//    WeightFilter 의 bandG, stableMs, emaAlpha 를 조정하세요.
//
//  시험해볼 동작                          기대 결과
//   텀블러를 가만히 둠                     stable=1, 상태 STABLE
//   책상을 톡 침                          raw 는 튀지만 filt 는 거의 그대로 (중앙값 효과)
//   텀블러를 들어올림                      filt 음수 → LIFTED
//   내려놓음                              약 2초 뒤 STABLE + 새 무게 출력
//   뚜껑을 세게 누름                       filt 급증 → DISTURBED (안정되면 원래 값)
//
//  명령: p (플로터 / 텍스트 출력 전환), b <g> (bandG), w <ms> (stableMs)
// =====================================================================
#include "pins.h"
#include "Hx711Lite.h"
#include "WeightFilter.h"

const float LIFT_THRESHOLD_G = -30;   // 이보다 작으면 들어올림 (하판이 매달려 음수)

Hx711Lite hx;
ScaleCal cal;
WeightFilter filt;
bool plotter = true;
bool wasStable = false;

const char *classify(float w, bool stable) {
  if (w < LIFT_THRESHOLD_G) return "LIFTED";
  return stable ? "STABLE" : "DISTURBED";
}

void setup() {
  Serial.begin(115200);
  delay(1500);
  pinMode(PIN_STATUS_LED, OUTPUT);
  hx.begin(PIN_HX711_DT, PIN_HX711_SCK);
  if (!cal.load()) {
    Serial.println("보정값 없음 → 01_loadcell_calibration 을 먼저 실행하세요");
    while (true) { statusLed(true); delay(100); statusLed(false); delay(900); }
  }
  Serial.printf("보정값: offset=%ld, cpg=%.3f\n", (long)cal.offset, cal.countsPerGram);
}

void loop() {
  if (Serial.available()) {
    String line = Serial.readStringUntil('\n'); line.trim();
    if (line.startsWith("p")) plotter = !plotter;
    else if (line.startsWith("b")) { filt.bandG = line.substring(1).toFloat(); Serial.printf("bandG=%.2f\n", filt.bandG); }
    else if (line.startsWith("w")) { filt.stableMs = line.substring(1).toInt(); Serial.printf("stableMs=%lu\n", (unsigned long)filt.stableMs); }
  }

  if (!hx.isReady()) return;
  uint32_t now = millis();
  float g = cal.toGrams(hx.readRaw());
  float f = filt.update(g, now);
  bool st = filt.isStable(now);
  statusLed(st);

  if (plotter) {
    Serial.printf("raw:%.1f filt:%.1f stable:%d\n", g, f, st ? 20 : 0);
  } else {
    Serial.printf("%8lu ms | raw %8.2f | filt %8.2f | %-9s | 안정 %4.1fs\n",
                  (unsigned long)now, g, f, classify(f, st), filt.stableForMs(now) / 1000.0f);
  }
  if (!plotter && st && !wasStable) Serial.printf("# 안정 무게 = %.2f g\n", filt.stableValue());
  wasStable = st;
}
