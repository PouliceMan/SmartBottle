// =====================================================================
//  05_led_ring : WS2812B 24구 링 색 변화 / 알림 / 마심 애니메이션 (빌드 순서 4단계)
//  - 빠른 모드(1초 = 1분)로 0 → 90분을 자동 재생: 옅은 파랑 → 주황(60분, 알림) → 빨강
//  - BOOT 버튼 = 마심 (파란 물결 + 타이머 리셋)
//  - 1초마다 '추정 전류' 출력 → 배터리 수명 계산에 사용 (실측과 비교해 보세요)
//
//  명령: p (팔레트 바꾸기 0/1/2), a (HALO/ARC 스타일), b <0-255> (평상시 밝기),
//        k <0-255> (알림 최대 밝기), j <분> (경과 시간 점프), f (빠른 모드), e (빈 병), l (들고 있음)
//
//  배선: 링 DIN ← 330Ω ← GPIO10,  링 5V ← 배터리(+) 또는 5V,  링 GND ↔ 보드 GND
//        링 전원 단자에 470~1000uF 전해 콘덴서 권장
// =====================================================================
#include <Adafruit_NeoPixel.h>
#include "pins.h"
#include "HydrationLed.h"

Adafruit_NeoPixel strip(LED_COUNT, PIN_LED_DIN, NEO_GRB + NEO_KHZ800);
HydrationLed led;

const uint32_t REMIND_MS = 60UL * 60UL * 1000UL;
bool fast = true;
bool emptyMode = false, liftedMode = false;
uint32_t simElapsedMs = 0;

const char *paletteName(LedPalette p) {
  switch (p) { case LedPalette::HUE_SWEEP: return "HUE_SWEEP(초록·노랑 경유)";
               case LedPalette::VIA_VIOLET: return "VIA_VIOLET(보라 경유)";
               default: return "SKY_AMBER_RED(흰빛·호박색 경유)"; }
}

void setup() {
  Serial.begin(115200);
  delay(1500);
  pinMode(PIN_STATUS_LED, OUTPUT);
  pinMode(PIN_BOOT_BTN, INPUT_PULLUP);
  pinMode(PIN_LED_PWR_EN, OUTPUT);
  digitalWrite(PIN_LED_PWR_EN, HIGH);   // (선택) 전원 스위치를 달았다면 ON. 극성은 회로에 맞게
  strip.begin();
  strip.show();
  led.begin(&strip);
  Serial.println("=== 05 LED ring ===  BOOT=마심, 명령: p a b k j f e l");
  Serial.printf("팔레트: %s\n", paletteName(led.palette));
}

void loop() {
  static uint32_t last = millis(), lastFrame = 0, lastPrint = 0;
  static bool lastBtn = false;
  uint32_t now = millis();
  uint32_t dt = now - last; last = now;
  simElapsedMs += fast ? dt * 60 : dt;
  if (fast && simElapsedMs > REMIND_MS * 3 / 2 + 10UL * 60 * 1000) simElapsedMs = 0;   // 100분 지나면 처음부터

  if (Serial.available()) {
    String line = Serial.readStringUntil('\n'); line.trim();
    char c = line.length() ? line[0] : 0;
    long v = line.substring(1).toInt();
    if (c == 'p') { led.palette = (LedPalette)(((uint8_t)led.palette + 1) % 3); Serial.printf("팔레트: %s\n", paletteName(led.palette)); }
    else if (c == 'a') { led.style = led.style == LedStyle::HALO ? LedStyle::ARC : LedStyle::HALO; Serial.println(led.style == LedStyle::ARC ? "ARC" : "HALO"); }
    else if (c == 'b') { led.baseLevel = constrain(v, 0, 255); Serial.printf("baseLevel=%u\n", led.baseLevel); }
    else if (c == 'k') { led.peakLevel = constrain(v, 0, 255); Serial.printf("peakLevel=%u\n", led.peakLevel); }
    else if (c == 'j') { simElapsedMs = (uint32_t)max(0L, v) * 60000UL; }
    else if (c == 'f') { fast = !fast; Serial.printf("빠른 모드 %s\n", fast ? "ON" : "OFF"); }
    else if (c == 'e') emptyMode = !emptyMode;
    else if (c == 'l') liftedMode = !liftedMode;
  }

  bool b = bootPressed();
  if (b && !lastBtn) { simElapsedMs = 0; led.celebrate(now); Serial.println("마심!"); }
  lastBtn = b;

  if (now - lastFrame >= 20) {                  // 50fps
    lastFrame = now;
    float progress = (float)simElapsedMs / REMIND_MS;
    bool reminder = progress >= 1.0f;
    LedMode mode = liftedMode ? LedMode::LIFTED : emptyMode ? LedMode::EMPTY : LedMode::NORMAL;
    led.render(progress, reminder, mode, now);
    statusLed(reminder);
  }

  if (now - lastPrint >= 1000) {
    lastPrint = now;
    float progress = (float)simElapsedMs / REMIND_MS;
    RGB8 c = HydrationLed::paletteColor(led.palette, progress);
    Serial.printf("경과 %3lu분 | progress %.2f | 색 (%3u,%3u,%3u) | 추정 전류 %.0f mA\n",
                  (unsigned long)(simElapsedMs / 60000), progress, c.r, c.g, c.b, led.estimateCurrentmA());
  }
}
