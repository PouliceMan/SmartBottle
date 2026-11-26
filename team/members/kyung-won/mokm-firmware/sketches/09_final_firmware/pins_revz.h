#pragma once
#include <Arduino.h>
// =====================================================================
//  SmartBottle Tier 0 (rev Z) 배선도 기준 핀 맵  (ESP32-C3 SuperMini)
//  ※ 01~08 테스트 스케치의 pins.h 와 핀 번호가 다릅니다. 이 스케치는 이 파일만 씁니다.
//
//   배선도                      GPIO
//   HX711 DOUT                  7
//   HX711 PD_SCK                10
//   MPU-6050 + OLED SDA / SCL   4 / 5      (I2C 공유: MPU 0x68, OLED 0x3C)
//   MPU-6050 INT                0      (deep sleep 깨우기 가능)
//   배터리 분배 30k/30k         1      (ADC1_CH1, 100nF 병렬)
//   Tare 버튼 (GND 쪽)           3      (내부 풀업 사용)
//   WS2812B DIN (330Ω)          6
//   VIN_DET 분배 11k/20k        20     (USB 5V 가 TP4056 입력에 있을 때 HIGH)
//   보드 내장 LED               8      (active LOW)
//   GPIO2/8/9 는 스트래핑 핀 → 외부 장치에 쓰지 않음
// =====================================================================
#define PIN_HX711_DT     7
#define PIN_HX711_SCK    10
#define PIN_I2C_SDA      4
#define PIN_I2C_SCL      5
#define PIN_MPU_INT      0
#define PIN_BAT_ADC      1
#define PIN_TARE_BTN     3
#define PIN_LED_DIN      6
#define PIN_VIN_DET      20
#define PIN_STATUS_LED   8

#define I2C_ADDR_MPU     0x68
#define I2C_ADDR_OLED    0x3C   // 0.96" SSD1306 (모듈 뒷면 점퍼가 0x78 이면 7비트로 0x3C)
#define I2C_FREQ_HZ      400000
#define LED_COUNT        24

// 배터리 분배: 30k/30k → 실제 전압 = ADC 전압 × 2   (멀티미터로 재서 b <V> 명령으로 보정)
#define BAT_DIV_RATIO    2.0f

inline void statusLed(bool on) { digitalWrite(PIN_STATUS_LED, on ? LOW : HIGH); }
