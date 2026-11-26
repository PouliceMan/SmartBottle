#pragma once
#include <Arduino.h>
// =====================================================================
//  Mok-m-alarm 공통 핀 맵  (ESP32-C3 SuperMini)
//  - 모든 테스트 스케치가 같은 배선을 쓰도록 이 파일을 공유합니다.
//  - 원본은 common/pins.h 이고, 각 스케치 폴더의 pins.h 는 복사본입니다.
//    핀을 바꾸면 common/ 에서 수정한 뒤 tools/sync_common.sh 로 다시 복사하세요.
//
//  핀 선택 원칙
//  - GPIO2, GPIO8, GPIO9 = 스트래핑 핀(부팅 모드 결정) → 외부 장치에 쓰지 않음
//      GPIO8 = 보드 내장 파란 LED (LOW 일 때 켜짐)
//      GPIO9 = 보드 BOOT 버튼 (누르면 LOW). 실행 중에는 일반 버튼으로 써도 됨
//  - Deep sleep 에서 깨울 수 있는 핀은 GPIO0~GPIO5 뿐 → MPU INT 는 여기에
//  - ADC 는 GPIO0~GPIO4 (ADC1) 만 사용 → 배터리 전압은 GPIO0
//  - GPIO20/21 = UART0. 21(TX)은 부팅 로그가 나오므로 LED 데이터선으로 쓰지 않음
// =====================================================================

#define PIN_BAT_ADC     0   // (선택) 배터리 전압 분배 100k/100k → ADC1_CH0
#define PIN_MPU_INT     1   // MPU-6050 INT → deep/light sleep 깨우기
#define PIN_HX711_DT    3   // HX711 DT(DOUT)
#define PIN_HX711_SCK   4   // HX711 SCK(PD_SCK)
#define PIN_SPARE       5   // 여분 (외부 버튼 등, deep sleep 깨우기 가능)
#define PIN_I2C_SDA     6   // MPU-6050 + OLED 공유 I2C
#define PIN_I2C_SCL     7
#define PIN_STATUS_LED  8   // 보드 내장 파란 LED (active LOW)
#define PIN_BOOT_BTN    9   // 보드 BOOT 버튼 (리셋 순간에는 누르지 말 것)
#define PIN_LED_DIN     10  // WS2812B 링 DIN (330Ω 직렬 저항 권장)
#define PIN_LED_PWR_EN  20  // (선택) LED 링 전원 차단용 MOSFET 제어

#define I2C_ADDR_MPU    0x68
#define I2C_ADDR_OLED   0x3C
#define I2C_FREQ_HZ     400000

#define LED_COUNT       24

// 보드 LED / 버튼 도우미
inline void statusLed(bool on) { digitalWrite(PIN_STATUS_LED, on ? LOW : HIGH); }
inline bool bootPressed()      { return digitalRead(PIN_BOOT_BTN) == LOW; }
