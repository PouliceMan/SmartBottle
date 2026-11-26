// =====================================================================
//  04_oled_display : 0.96" OLED 물방울 UI 단독 테스트 (센서 없이)
//  - 경과 시간이 지날수록 물방울의 물이 줄고, 알림 시점엔 테두리 깜빡 + DRINK NOW!
//  - BOOT 버튼 = "120ml 마심" → 물이 차오르는 애니메이션
//  - 기본은 빠른 모드(1초 = 1분) 라서 1시간 흐름을 1분 만에 볼 수 있음
//
//  명령: f (빠른 모드 on/off), d <ml> (마심), l (들고 있음 토글), e (빈 병 토글),
//        s (10분 스누즈), m <분> (알림 시간), r (오늘 합계 초기화)
// =====================================================================
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>
#include "pins.h"
#include "WaterDropUI.h"

Adafruit_SSD1306 display(128, 64, &Wire, -1);
WaterDropUI ui;
UiModel model;

bool fast = true;              // 1초 = 1분
uint32_t simElapsedMs = 0;     // 시뮬레이션 경과(ms)
uint32_t snoozeLeftMs = 0;

void drink(uint16_t ml) {
  simElapsedMs = 0;
  snoozeLeftMs = 0;
  model.todayMl += ml;
  ui.onDrank(ml, millis());
  Serial.printf("마심 +%uml (오늘 %uml)\n", ml, model.todayMl);
}

void setup() {
  Serial.begin(115200);
  delay(1500);
  pinMode(PIN_STATUS_LED, OUTPUT);
  pinMode(PIN_BOOT_BTN, INPUT_PULLUP);
  Wire.begin(PIN_I2C_SDA, PIN_I2C_SCL, I2C_FREQ_HZ);
  if (!display.begin(SSD1306_SWITCHCAPVCC, I2C_ADDR_OLED)) {
    Serial.println("OLED 없음 → 00_i2c_scanner 로 주소 확인 (0x3C / 0x3D)");
    while (true) { statusLed(true); delay(100); statusLed(false); delay(400); }
  }
  display.setTextWrap(false);
  ui.begin(&display);
  model.remindSec = 60 * 60;
  model.goalMl = 2000;
  Serial.println("=== 04 OLED water drop UI ===  BOOT=마심, 명령: f d l e s m r");
}

void loop() {
  static uint32_t last = millis(), lastFrame = 0;
  static bool lastBtn = false;
  uint32_t now = millis();
  uint32_t dt = now - last; last = now;

  uint32_t scaled = fast ? dt * 60 : dt;
  simElapsedMs += scaled;
  snoozeLeftMs = snoozeLeftMs > scaled ? snoozeLeftMs - scaled : 0;

  if (Serial.available()) {
    String line = Serial.readStringUntil('\n'); line.trim();
    char c = line.length() ? line[0] : 0;
    if (c == 'f') { fast = !fast; Serial.printf("빠른 모드 %s\n", fast ? "ON (1초=1분)" : "OFF"); }
    else if (c == 'd') drink(line.length() > 1 ? line.substring(1).toInt() : 120);
    else if (c == 'l') model.lifted = !model.lifted;
    else if (c == 'e') model.empty = !model.empty;
    else if (c == 's') snoozeLeftMs = 10UL * 60 * 1000;
    else if (c == 'm') { model.remindSec = max(1L, line.substring(1).toInt()) * 60; Serial.printf("알림 %lu분\n", (unsigned long)(model.remindSec / 60)); }
    else if (c == 'r') model.todayMl = 0;
  }

  bool b = bootPressed();
  if (b && !lastBtn) drink(120);
  lastBtn = b;

  if (now - lastFrame >= 66) {                     // 약 15fps
    lastFrame = now;
    model.elapsedSec    = simElapsedMs / 1000;
    model.snoozed       = snoozeLeftMs > 0;
    model.snoozeLeftSec = snoozeLeftMs / 1000;
    model.reminder      = model.elapsedSec >= model.remindSec && !model.snoozed;
    ui.draw(model, now);
    statusLed(model.reminder && (now / 500) % 2);
  }
}
