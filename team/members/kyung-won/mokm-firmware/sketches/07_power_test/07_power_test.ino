// =====================================================================
//  07_power_test : 전류 측정 & 깨우기 테스트 (빌드 순서 5단계 "Power saving")
//
//  ※ 전류는 USB 를 뽑고 배터리 + 멀티미터(직렬, mA 레인지)로 재야 합니다.
//    USB 가 연결되어 있으면 보드가 USB 전원을 쓰므로 배터리 전류가 의미 없습니다.
//
//  사용법
//   1) USB 연결 상태에서 시리얼 모니터를 열고 리셋 → 5초 안에 숫자(1~4) 입력 → NVS 저장
//   2) USB 분리, 배터리+멀티미터 연결, 리셋 → 저장된 모드로 실행 → 전류 기록
//      (입력이 없으면 마지막으로 저장된 모드로 실행)
//
//   1 ACTIVE_ALL   : 전부 켜짐 (OLED 표시, LED 링 평상시 밝기, 센서 상시 측정)
//   2 ACTIVE_MIN   : ESP 는 깨어 있고 OLED 끔, LED 링 '검정'(대기전류만), HX711 절전, MPU 가속도만
//   3 LIGHT_SLEEP  : 2 + ESP light sleep (1초 타이머 or MPU INT 로 깨어남, RAM 유지)
//   4 DEEP_SLEEP   : 2 + ESP deep sleep (10초 타이머 or MPU INT, 깨면 재부팅)
//
//  보드 파란 LED: 깨어날 때 짧게 1번 = 타이머, 3번 = MPU INT(움직임)
//  비교 포인트: 1 vs 2 차이 = OLED+LED 링 점등분,  2 vs 3/4 차이 = ESP32 자체
//              2 에서도 링 대기전류(24개 × ~1mA)가 남는지 → 전원 차단 MOSFET 필요성 판단
// =====================================================================
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>
#include <Adafruit_NeoPixel.h>
#include <Preferences.h>
#include "esp_sleep.h"
#include "driver/gpio.h"
#include "pins.h"
#include "Hx711Lite.h"
#include "MotionSense.h"

enum Mode : uint8_t { M_NONE = 0, M_ACTIVE_ALL = 1, M_ACTIVE_MIN = 2, M_LIGHT_SLEEP = 3, M_DEEP_SLEEP = 4 };
const char *MODE_NAME[] = {"-", "ACTIVE_ALL", "ACTIVE_MIN", "LIGHT_SLEEP", "DEEP_SLEEP"};

Adafruit_SSD1306 display(128, 64, &Wire, -1);
Adafruit_NeoPixel strip(LED_COUNT, PIN_LED_DIN, NEO_GRB + NEO_KHZ800);
Hx711Lite hx;
MotionSense motion;
bool oledOk = false, imuOk = false;
Mode mode = M_NONE;

RTC_DATA_ATTR uint32_t bootCount = 0;   // deep sleep 에서도 유지되는 변수

void blink(int n) { for (int i = 0; i < n; i++) { statusLed(true); delay(40); statusLed(false); delay(160); } }

float batteryVolts() {                  // 100k/100k 분배 → ×2. 분배기를 안 달았으면 의미 없음
  return analogReadMilliVolts(PIN_BAT_ADC) * 2 / 1000.0f;
}

Mode chooseMode() {
  Preferences p; p.begin("mokm", false);
  Mode saved = (Mode)p.getUChar("pmode", M_ACTIVE_ALL);
  Serial.printf("\n=== 07 Power test (boot #%lu) ===\n", (unsigned long)bootCount);
  Serial.println("1 ACTIVE_ALL | 2 ACTIVE_MIN | 3 LIGHT_SLEEP | 4 DEEP_SLEEP");
  Serial.printf("5초 안에 숫자 입력 (현재 저장: %d %s)\n", saved, MODE_NAME[saved]);
  uint32_t t0 = millis();
  while (millis() - t0 < 5000) {
    if (Serial.available()) {
      int c = Serial.read();
      if (c >= '1' && c <= '4') { saved = (Mode)(c - '0'); p.putUChar("pmode", saved); break; }
    }
    delay(10);
  }
  p.end();
  Serial.printf("→ %s 실행\n", MODE_NAME[saved]);
  return saved;
}

void peripheralsLowPower() {
  if (oledOk) display.ssd1306_command(SSD1306_DISPLAYOFF);   // OLED 절전 (화면 내용은 유지)
  strip.clear(); strip.show();                               // 검정 = 링 대기전류만 남음
  digitalWrite(PIN_LED_PWR_EN, LOW);                         // (선택) 전원 차단 회로가 있으면 OFF
  hx.powerDown();                                            // HX711 ~1uA
  if (imuOk) {
    motion.accelOnlyMode(true);                              // 자이로 대기
    motion.enableMotionInterrupt(15, 20);                    // 움직이면 INT HIGH
    motion.clearMotionInterrupt();                           // 래치 해제 (안 하면 바로 깨어남)
  }
}

void setup() {
  bootCount++;
  Serial.begin(115200);
  pinMode(PIN_STATUS_LED, OUTPUT);
  pinMode(PIN_LED_PWR_EN, OUTPUT);
  digitalWrite(PIN_LED_PWR_EN, HIGH);
  pinMode(PIN_MPU_INT, INPUT_PULLDOWN);
  gpio_hold_dis((gpio_num_t)PIN_HX711_SCK);                  // deep sleep 에서 걸어둔 hold 해제
  gpio_hold_dis((gpio_num_t)PIN_LED_DIN);

  esp_sleep_wakeup_cause_t cause = esp_sleep_get_wakeup_cause();
  Wire.begin(PIN_I2C_SDA, PIN_I2C_SCL, I2C_FREQ_HZ);
  hx.begin(PIN_HX711_DT, PIN_HX711_SCK);
  strip.begin();

  if (cause == ESP_SLEEP_WAKEUP_GPIO || cause == ESP_SLEEP_WAKEUP_TIMER) {
    mode = M_DEEP_SLEEP;                                     // deep sleep 에서 깨어난 경우 그대로 계속
    imuOk = motion.begin(Wire, I2C_ADDR_MPU);
    oledOk = display.begin(SSD1306_SWITCHCAPVCC, I2C_ADDR_OLED);
    blink(cause == ESP_SLEEP_WAKEUP_GPIO ? 3 : 1);
  } else {
    delay(1500);
    mode = chooseMode();
    imuOk = motion.begin(Wire, I2C_ADDR_MPU);
    oledOk = display.begin(SSD1306_SWITCHCAPVCC, I2C_ADDR_OLED);
    Serial.printf("IMU %s, OLED %s, 배터리 %.2fV(분배기 있을 때)\n", imuOk ? "OK" : "없음", oledOk ? "OK" : "없음", batteryVolts());
  }

  if (mode == M_ACTIVE_ALL) {
    if (oledOk) {
      display.clearDisplay(); display.setTextColor(SSD1306_WHITE);
      display.setTextSize(2); display.setCursor(0, 10); display.print("ACTIVE");
      display.setTextSize(1); display.setCursor(0, 40); display.print("power test mode 1");
      display.display();
    }
    for (int i = 0; i < LED_COUNT; i++) strip.setPixelColor(i, 6, 22, 36);   // 평상시 halo 밝기 정도
    strip.show();
  } else {
    peripheralsLowPower();
  }
  if (mode == M_ACTIVE_MIN || mode == M_LIGHT_SLEEP) Serial.println("USB 를 분리하면 시리얼은 끊깁니다. LED 깜빡임으로 확인하세요.");
}

void loop() {
  static uint32_t lastBlink = 0, wakeTimer = 0, wakeInt = 0;

  switch (mode) {
    case M_ACTIVE_ALL: {                                     // 센서를 계속 읽는 '최악' 상태
      if (hx.isReady()) hx.readRaw();
      if (imuOk) motion.update(millis());
      if (millis() - lastBlink > 2000) { lastBlink = millis(); blink(1); }
      delay(10);
      break;
    }
    case M_ACTIVE_MIN: {
      if (millis() - lastBlink > 2000) { lastBlink = millis(); blink(1); }
      delay(10);
      break;
    }
    case M_LIGHT_SLEEP: {
      esp_sleep_enable_timer_wakeup(1000000ULL);             // 1초
      gpio_wakeup_enable((gpio_num_t)PIN_MPU_INT, GPIO_INTR_HIGH_LEVEL);
      esp_sleep_enable_gpio_wakeup();
      esp_light_sleep_start();                               // 여기서 잠들었다가 깨면 다음 줄부터 계속
      if (esp_sleep_get_wakeup_cause() == ESP_SLEEP_WAKEUP_GPIO) {
        wakeInt++;
        if (imuOk) motion.clearMotionInterrupt();
        blink(3);
      } else {
        wakeTimer++;
        if (wakeTimer % 5 == 0) blink(1);                    // 5초마다 살아있음 표시
      }
      break;
    }
    case M_DEEP_SLEEP: {
      if (imuOk) motion.clearMotionInterrupt();
      // deep sleep 중에도 HX711 SCK=HIGH(절전), LED DIN=LOW 유지
      digitalWrite(PIN_HX711_SCK, HIGH);
      pinMode(PIN_LED_DIN, OUTPUT); digitalWrite(PIN_LED_DIN, LOW);
      gpio_hold_en((gpio_num_t)PIN_HX711_SCK);
      gpio_hold_en((gpio_num_t)PIN_LED_DIN);
      gpio_deep_sleep_hold_en();
      esp_sleep_enable_timer_wakeup(10ULL * 1000000ULL);     // 10초
      esp_deep_sleep_enable_gpio_wakeup(1ULL << PIN_MPU_INT, ESP_GPIO_WAKEUP_GPIO_HIGH);   // GPIO0~5 만 가능
      Serial.flush();
      esp_deep_sleep_start();                                // 깨어나면 setup() 부터 다시
      break;
    }
    default: delay(100);
  }
}
