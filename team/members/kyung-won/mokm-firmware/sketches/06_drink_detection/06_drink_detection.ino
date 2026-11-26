// =====================================================================
//  06_drink_detection : 물 섭취 감지 알고리즘 (빌드 순서 3단계, 핵심)
//  로드셀(HX711) → DrinkDetector → 시리얼 이벤트 로그   [스탠드(받침대) 방식]
//
//  스탠드 방식: 텀블러를 들면 무게가 음수가 아니라 0g 근처로 내려갑니다.
//   → 들어올림 기준 = +30g 미만 (빈 받침대도 같은 상태로 취급)
//   → IMU 는 받침대에 있으므로 '마시는 자세'는 쓰지 않고, 더블탭 스누즈에만 사용
//   → 빈 받침대가 5초 이상 안정이면 0점을 자동으로 다시 맞춤 (z 로 끄기/켜기)
//
//  준비: 01 로 보정 저장 (IMU 를 쓰려면 03 으로 기준 자세 L 저장)
//  테스트 중엔  m 1  로 알림 시간을 1분으로 줄이면 편합니다.
//
//  시리얼 출력
//   EVT,<ms>,<이벤트>,<g>,<baseline>,<오늘합계>   ← 그대로 복사해 엑셀/구글시트에 붙여넣기
//   1초마다 상태줄: 상태, 무게, 기준무게, 경과, 알림 여부
//
//  시험 시나리오 (README 의 체크리스트 참고)
//   한 모금 마시기 / 들었다 그냥 놓기 / 뚜껑 누르기 / 리필 / 빨대로 마시기 / 물 버리기
//
//  명령: m <분> 알림시간, d <g> 마심 최소량, z 자동 0점 on/off, t 지금 0점 맞춤(빈 받침대),
//        e 빈 텀블러 무게로 지정(현재 무게), L 기준자세 저장,
//        r 오늘 합계 초기화, i IMU 자세판정 on/off(스탠드에서는 기본 OFF), s 상태줄 on/off, h 도움말
//  BOOT 버튼 / 더블탭 = 10분 스누즈
// =====================================================================
#include <Wire.h>
#include "pins.h"
#include "Hx711Lite.h"
#include "WeightFilter.h"
#include "MotionSense.h"
#include "DrinkDetector.h"

Hx711Lite hx;
ScaleCal cal;
WeightFilter filt;
MotionSense motion;
DrinkDetector det;

bool imuOk = false, useImu = false, statusLine = true;   // useImu: 병에 IMU 를 붙였을 때만 true
bool autoZero = true;

void help() {
  Serial.println(F("명령: m <분> | d <g> | z (자동 0점) | t (0점) | e (빈 텀블러) | L (기준자세) | r (오늘 초기화) | i (IMU 자세판정) | s (상태줄) | h"));
}

void fmtElapsed(char *buf, size_t n, uint32_t ms) {
  uint32_t s = ms / 1000;
  snprintf(buf, n, "%lu:%02lu:%02lu", (unsigned long)(s / 3600), (unsigned long)((s / 60) % 60), (unsigned long)(s % 60));
}

void setup() {
  Serial.begin(115200);
  delay(1500);
  pinMode(PIN_STATUS_LED, OUTPUT);
  pinMode(PIN_BOOT_BTN, INPUT_PULLUP);
  Wire.begin(PIN_I2C_SDA, PIN_I2C_SCL, I2C_FREQ_HZ);
  hx.begin(PIN_HX711_DT, PIN_HX711_SCK);

  Serial.println("\n=== 06 Drink detection ===");
  if (!cal.load()) {
    Serial.println("보정값 없음 → 01_loadcell_calibration 먼저");
    while (true) { statusLed(true); delay(100); statusLed(false); delay(900); }
  }
  imuOk = motion.begin(Wire, I2C_ADDR_MPU);
  Serial.printf("IMU: %s%s\n", imuOk ? "OK" : "없음 (무게만으로 동작)",
                imuOk && !motion.hasReference() ? "  ※ 기준자세 미저장 → L" : "");

  det.cfg.remindMs = 60UL * 60UL * 1000UL;
  det.cfg.liftThresholdG = 30;     // 스탠드: 들면 0g 근처 → 30g 미만이면 '들어올림'(빈 받침대 포함)
  det.cfg.liftHystG      = 10;     // 40g 넘으면 '내려놓음'
  det.cfg.drinkMinG      = 8;      // 스탠드 방식은 자세 보조가 없어 문턱을 약간 높게
  Serial.printf("스탠드 모드: 들어올림 <%.0fg, 마심 ≥%.0fg, 리필 ≥%.0fg\n",
                det.cfg.liftThresholdG, det.cfg.drinkMinG, det.cfg.refillMinG);
  if (cal.emptyBottleG >= 0) det.setEmptyWeight(cal.emptyBottleG);
  det.begin(millis());
  help();
  Serial.println("EVT,ms,event,grams,baseline,todayMl");
}

void loop() {
  uint32_t now = millis();

  // ---- 1) IMU 100Hz ----
  static uint32_t lastImu = 0;
  if (imuOk && now - lastImu >= 10) {
    lastImu = now;
    motion.update(now);
    if (motion.consumeDoubleTap()) det.snooze(now);
  }

  // ---- 2) 로드셀 (준비될 때마다, 10SPS) → 필터 → 감지기 ----
  if (hx.isReady()) {
    float g = cal.toGrams(hx.readRaw());
    filt.update(g, now);
    const MotionState *m = (imuOk && useImu) ? &motion.state() : nullptr;
    det.update(now, filt.value(), filt.isStable(now), filt.stableValue(), m);

    // 빈 받침대 자동 0점: 들려 있고(LIFTED) 5초 이상 안정이며 |값| ≤ 6g 일 때만
    if (autoZero && det.isLifted() && filt.isStable(now) && filt.stableForMs(now) >= 5000) {
      float z = filt.stableValue();
      if (fabsf(z) <= 6.0f && fabsf(z) >= 0.3f) {
        cal.offset += (int32_t)lroundf(z * cal.countsPerGram);
        filt.reset();
        Serial.printf("# 자동 0점: %.2fg 보정\n", z);
      }
    }
  }

  // ---- 3) 이벤트 출력 ----
  DrinkEvent e;
  while (det.pollEvent(e)) {
    Serial.printf("EVT,%lu,%s,%.1f,%.1f,%.0f\n", (unsigned long)e.ms, DrinkDetector::name(e.type),
                  e.grams, det.baseline(), det.todayMl());
  }

  // ---- 4) 버튼 = 스누즈 ----
  static bool lastBtn = false;
  bool b = bootPressed();
  if (b && !lastBtn) det.snooze(now);
  lastBtn = b;

  // ---- 5) 보드 LED: 알림 중 깜빡, 들고 있으면 켜짐 ----
  if (det.reminderActive(now)) statusLed((now / 300) % 2);
  else statusLed(det.isLifted());

  // ---- 6) 상태줄 1초마다 ----
  static uint32_t lastStatus = 0;
  if (statusLine && now - lastStatus >= 1000) {
    lastStatus = now;
    char el[16]; fmtElapsed(el, sizeof(el), det.elapsedMs(now));
    Serial.printf("# %-9s w=%7.1f base=%7.1f | 경과 %s (%.0f%%)%s%s%s",
                  DrinkDetector::name(det.state()), filt.value(), det.baseline(), el,
                  det.progress(now) * 100, det.reminderActive(now) ? " | 알림!" : "",
                  det.snoozed(now) ? " | 스누즈" : "", det.isEmpty() ? " | 빈병" : "");
    if (imuOk) {
      const MotionState &s = motion.state();
      Serial.printf(" | tilt %.0f° still=%d drink=%d", s.tiltDeg, s.still, s.drinkPose);
    }
    Serial.println();
  }

  // ---- 7) 명령 ----
  if (Serial.available()) {
    String line = Serial.readStringUntil('\n'); line.trim();
    char c = line.length() ? line[0] : 0;
    if (c == 'm') { long mins = max(1L, line.substring(1).toInt()); det.cfg.remindMs = mins * 60000UL; Serial.printf("알림 %ld분\n", mins); }
    else if (c == 'e') {
      if (!det.hasBaseline()) Serial.println("아직 안정 무게 없음");
      else { cal.emptyBottleG = det.baseline(); cal.save(); det.setEmptyWeight(cal.emptyBottleG);
             Serial.printf("빈 텀블러 무게 = %.1fg 저장\n", cal.emptyBottleG); }
    }
    else if (c == 'L' && imuOk) Serial.println(motion.calibrate(true) ? "기준 자세 저장" : "움직임 감지 → 다시");
    else if (c == 'd') { float v = line.substring(1).toFloat(); if (v >= 2) { det.cfg.drinkMinG = v; Serial.printf("마심 최소량 = %.1fg\n", v); } }
    else if (c == 'z') { autoZero = !autoZero; Serial.printf("자동 0점 %s\n", autoZero ? "ON" : "OFF"); }
    else if (c == 't') {
      float z = filt.stableValue();
      if (fabsf(z) > 15) Serial.println("받침대가 비어 있지 않음 (|값| > 15g)");
      else { cal.offset += (int32_t)lroundf(z * cal.countsPerGram); filt.reset(); Serial.printf("0점 맞춤 (%.2fg 보정)\n", z); }
    }
    else if (c == 'r') det.resetToday();
    else if (c == 'i') { useImu = !useImu; Serial.printf("IMU 사용 %s\n", useImu ? "ON" : "OFF (무게만)"); }
    else if (c == 's') statusLine = !statusLine;
    else if (c == 'h') help();
  }
}
