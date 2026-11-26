// =====================================================================
//  00_i2c_scanner : 배선 첫 확인
//  - I2C(SDA=GPIO6, SCL=GPIO7)에 MPU-6050(0x68)과 OLED(0x3C)가 보이는지 확인
//  - 보드 파란 LED 깜빡임 = 보드가 살아있음
//  통과 기준: "0x3C OLED", "0x68 MPU-6050" 두 줄이 모두 출력
//  ※ MPU 의 AD0 핀이 HIGH 면 주소가 0x69 가 됩니다.
// =====================================================================
#include <Wire.h>
#include "pins.h"

void setup() {
  Serial.begin(115200);
  delay(1500);                         // USB CDC 연결 대기
  pinMode(PIN_STATUS_LED, OUTPUT);
  pinMode(PIN_BOOT_BTN, INPUT_PULLUP);
  Wire.begin(PIN_I2C_SDA, PIN_I2C_SCL, 100000);
  Serial.println("\n=== Mok-m-alarm I2C scanner ===");
  Serial.printf("SDA=GPIO%d, SCL=GPIO%d\n", PIN_I2C_SDA, PIN_I2C_SCL);
}

void loop() {
  int found = 0;
  bool oled = false, mpu = false;
  for (uint8_t addr = 1; addr < 127; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      found++;
      Serial.printf("  0x%02X", addr);
      if (addr == 0x3C || addr == 0x3D) { Serial.print("  OLED (SSD1306/SSD1315)"); oled = true; }
      if (addr == 0x68 || addr == 0x69) { Serial.print("  MPU-6050"); mpu = true; }
      Serial.println();
    }
  }
  if (found == 0) Serial.println("  장치 없음 → SDA/SCL 바뀜, 3V3/GND, 납땜 확인");
  Serial.printf("결과: OLED %s / MPU-6050 %s\n\n", oled ? "OK" : "없음", mpu ? "OK" : "없음");

  for (int i = 0; i < 6; i++) { statusLed(i % 2 == 0); delay(250); }
  statusLed(false);
  delay(1000);
}
