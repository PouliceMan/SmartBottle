// =====================================================================
//  03_mpu6050_motion : MPU-6050 으로 자세/정지/마시는 동작/더블탭/INT 확인
//
//  처음 한 번: 기기를 책상 위에 수평으로 두고  L  → 기준 자세 저장 (NVS)
//  (기준 자세를 저장하므로 MPU 를 어느 방향으로 붙여도 됩니다)
//
//  시험해볼 동작                    기대 결과 (텍스트 모드)
//   책상 위에 가만히               still=1, level=1, tilt ≈ 0~2°
//   텀블러째 들어서 마시는 흉내       tilt 50~110°, 0.6초 뒤 DRINK=1
//   거꾸로 들고 1.5초               POUR=1
//   책상 위 기기를 톡톡 두 번         ">> DOUBLE TAP"
//   들어올리는 순간                  ">> INT (motion)" ← GPIO1 배선 확인 (sleep 깨우기용)
//
//  명령: L (기준 자세 저장), p (플로터/텍스트), d <deg> (drinkDeg), t <g> (tapG), m <thr> (INT 감도)
// =====================================================================
#include <Wire.h>
#include "pins.h"
#include "MotionSense.h"

MotionSense motion;
bool plotter = false;
volatile uint32_t intCount = 0;
uint8_t intThr = 15;

void IRAM_ATTR onMpuInt() { intCount = intCount + 1; }

void setup() {
  Serial.begin(115200);
  delay(1500);
  pinMode(PIN_STATUS_LED, OUTPUT);
  pinMode(PIN_MPU_INT, INPUT_PULLDOWN);
  Wire.begin(PIN_I2C_SDA, PIN_I2C_SCL, I2C_FREQ_HZ);

  if (!motion.begin(Wire, I2C_ADDR_MPU)) {
    Serial.println("MPU-6050 없음 → 00_i2c_scanner 로 확인");
    while (true) { statusLed(true); delay(100); statusLed(false); delay(400); }
  }
  if (!motion.hasReference()) Serial.println("※ 저장된 기준 자세 없음 → 책상 위에 두고 L 입력");
  motion.enableMotionInterrupt(intThr, 20);
  attachInterrupt(digitalPinToInterrupt(PIN_MPU_INT), onMpuInt, RISING);
  Serial.println("=== 03 MPU-6050 motion ===  (명령: L, p, d <deg>, t <g>, m <thr>)");
}

void loop() {
  static uint32_t lastRead = 0, lastPrint = 0, lastInt = 0;
  uint32_t now = millis();

  if (Serial.available()) {
    String line = Serial.readStringUntil('\n'); line.trim();
    char c = line.length() ? line[0] : 0;
    if (c == 'L') Serial.println(motion.calibrate(true) ? "기준 자세 저장 완료" : "움직임 감지됨 → 가만히 두고 다시");
    else if (c == 'p') plotter = !plotter;
    else if (c == 'd') { motion.drinkDeg = line.substring(1).toFloat(); Serial.printf("drinkDeg=%.0f\n", motion.drinkDeg); }
    else if (c == 't') { motion.tapG = line.substring(1).toFloat(); Serial.printf("tapG=%.2f\n", motion.tapG); }
    else if (c == 'm') { intThr = line.substring(1).toInt(); motion.enableMotionInterrupt(intThr, 20); Serial.printf("INT thr=%u (x2mg)\n", intThr); }
  }

  if (now - lastRead >= 10) {                  // 100Hz
    lastRead = now;
    const MotionState &s = motion.update(now);
    statusLed(s.drinkPose || s.inverted);
    if (motion.consumeDoubleTap()) Serial.println(">> DOUBLE TAP (스누즈 등에 사용)");

    if (plotter) {
      Serial.printf("tilt:%.1f gyro:%.1f tapDev_x100:%.1f still:%d drink:%d\n",
                    s.tiltDeg, s.gyroDps, s.tapDevG * 100, s.still ? 10 : 0, s.drinkPose ? 50 : 0);
    } else if (now - lastPrint >= 250) {
      lastPrint = now;
      Serial.printf("tilt %6.1f° | gyro %6.1f dps | |a| %.3fg | still=%d level=%d DRINK=%d POUR=%d\n",
                    s.tiltDeg, s.gyroDps, s.accG, s.still, s.level, s.drinkPose, s.inverted);
    }
  }

  if (intCount != lastInt) {
    lastInt = intCount;
    motion.clearMotionInterrupt();            // latch 해제 (안 하면 INT 가 계속 HIGH)
    if (!plotter) Serial.printf(">> INT (motion) #%lu\n", (unsigned long)lastInt);
  }
}
