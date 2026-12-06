// =====================================================================
//  09_final_firmware : 목말람 통합 펌웨어 (배선도 rev Z 기준, 스탠드 방식)
//
//  하는 일
//   - 로드셀(HX711) → 필터 → DrinkDetector 로 "마셨다 / 채웠다 / 버렸다" 판정
//   - 0.96" OLED(0x3C, MPU 와 I2C 공유, 선택): 물방울 UI (마지막 섭취 후 경과, 오늘 합계). 평소엔 꺼져 있다가 이벤트 때 켜짐
//     OLED 를 빼면 부팅 때 자동으로 감지해 화면 없이 동작 (2026-11-26: OLED 미사용 방침)
//   - WS2812B 링: 마신 뒤 경과 시간을 색으로 표시(옅은 파랑 → 주황 알림 → 빨강), 마시면 파란 물결
//   - MPU-6050: 부팅 때 연결 여부만 확인하고 현재는 사용하지 않음 (2026-11-30: 더블탭 스누즈 제거, 스누즈는 버튼으로만)
//     스탠드 방식이라 병 자세 판정도 쓰지 않음. 나중에 절전 기능의 "건드리면 깨우기"(INT=GPIO0) 용으로 남겨 둠
//   - 스누즈(텀블러가 있을 때 버튼 짧게): 누를 때마다 30분씩, 처음 누른 때부터 최대 90분. 민트 깜빡임 횟수 = 단계
//     스누즈 중에는 링이 민트색으로 천천히 숨쉬고, 시간이 다 되거나 마시면 끝남
//   - 배터리 전압(GPIO1), USB 충전 감지(GPIO20), Tare 버튼(GPIO3)
//   - 판정 결과는 시리얼로 EVT 줄 출력 (나중에 BLE/앱으로 보낼 때 같은 이벤트를 사용)
//
//  처음 쓸 때 (보정값이 없으면 링의 첫 LED 가 빨갛게 깜빡임)
//   1) 시리얼 모니터 115200, 줄 바꿈(New Line)
//   2) 받침대를 비우고  t          (영점)
//   3) 무게를 아는 물건을 올리고  c 360   (그 무게(g)를 입력)
//   4) s  (저장)   → 이후에는 전원을 껐다 켜도 유지됩니다
//   * 이전에 01 스케치로 저장한 값이 있으면 그대로 불러옵니다 (같은 NVS 공간 "mokm")
//
//  Tare 버튼 (GPIO3)
//   - 짧게: 받침대가 비어 있으면 영점(t), 텀블러가 올라가 있으면 알림 스누즈
//   - 3초 이상: 오늘 합계 초기화
//
//  시리얼 명령 (그래프 뷰어 loadcell_viewer.html 과 호환)
//   t 영점 | c <g> 보정 | s 저장 | l 불러오기 | r 실시간 출력(raw/grams/filt/stable) on/off
//   n 잡음 테스트(10초, 손대지 말 것) | m <분> 알림 시간 | d <g> 마심 최소량 | w <ms> 안정 판정 시간
//   z 자동 0점 on/off | e 현재 무게를 빈 텀블러 무게로 저장 | x 오늘 합계 초기화 | L IMU 기준 자세 저장
//   o <초> OLED 켜 두는 시간 (0 = 항상 켜짐) | g <ml> 하루 목표량
//   b <V> 배터리 전압 보정(멀티미터 값) | p 상태 한 줄 출력 | h 도움말
// =====================================================================
#include <Wire.h>
#include <Preferences.h>
#include <Adafruit_NeoPixel.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>
#include "pins_revz.h"
#include "Hx711Lite.h"
#include "WeightFilter.h"
#include "MotionSense.h"
#include "DrinkDetector.h"
#include "HydrationLed.h"
#include "WaterDropUI.h"
#include "BleLink.h"

// ---------------- 기본 설정 (명령으로 바꾸고 NVS 에 저장됨) ----------------
static const uint32_t DEFAULT_REMIND_MIN = 60;      // 마신 뒤 알림까지 (분)
static const float    DEFAULT_DRINK_MIN_G = 8;      // 이 이상 줄면 '마심'
static const uint32_t STABLE_MS           = 3000;   // 올려둔 뒤 이만큼 가만히 있어야 평가 (크리프 가라앉기 대기)
static const float    LIFT_G              = 30;     // 스탠드: 이 값 미만이면 '들어올림'(빈 받침대 포함)
static const float    LIFT_HYST_G         = 10;     // 40g 넘으면 '내려놓음'
static const float    BAT_LOW_V           = 3.50f;  // 이하: 링으로 저전압 경고
static const float    BAT_CRIT_V          = 3.30f;  // 이하: 링 끔 (WS2812B 는 3.5V 아래에서 불안정)
static const uint32_t TARE_LONG_MS        = 3000;

Adafruit_NeoPixel strip(LED_COUNT, PIN_LED_DIN, NEO_GRB + NEO_KHZ800);
HydrationLed led;
Hx711Lite hx;
ScaleCal cal;
WeightFilter filt;
MotionSense motion;
DrinkDetector det;
Adafruit_SSD1306 display(128, 64, &Wire, -1);
WaterDropUI ui;
UiModel model;
BleLink ble;                                       // 앱 연동 (BleLink.h)

bool calOk = false, imuOk = false, oledOk = false, oledOn = false;
uint32_t oledTimeoutMs = 30000, oledAwakeUntil = 0;
uint16_t goalMl = 2000;
bool streamOut = false, autoZero = true;
float batCal = 1.0f, batV = 0, batPct = 0;
bool usbPresent = false, batLow = false, batCrit = false;
int32_t lastRaw = 0;
uint32_t drinkMinSaved = 0;

// 확인용 링 효과. 평소 링 색(옅은 파랑 → 주황 → 빨강)·마심 물결(파랑)과 헷갈리지 않게 (2026-11-26 사용자 요청)
//  SOLID : 한 번 켜짐          BLINK : 짧게 여러 번 깜빡임          SWEEP : 한 바퀴 차오른 뒤 잠깐 유지하고 사라짐
enum class FlashKind : uint8_t { SOLID, BLINK, SWEEP };
struct Flash {
  uint32_t start = 0, until = 0;
  uint8_t r = 0, g = 0, b = 0, n = LED_COUNT;
  FlashKind kind = FlashKind::SOLID;
  uint8_t blinks = 1;
  uint16_t onMs = 110, periodMs = 220;    // BLINK: 켜짐 시간 / 한 번 깜빡이는 주기
} flashCfg;
void startFlash(uint8_t r, uint8_t g, uint8_t b, uint16_t ms, uint8_t n = LED_COUNT,
                FlashKind kind = FlashKind::SOLID, uint8_t blinks = 1) {
  uint32_t now = millis();
  flashCfg.start = now; flashCfg.until = now + ms;
  flashCfg.r = r; flashCfg.g = g; flashCfg.b = b; flashCfg.n = n ? n : 1;
  flashCfg.kind = kind; flashCfg.blinks = blinks ? blinks : 1;
}
void startBlink(uint8_t r, uint8_t g, uint8_t b, uint8_t blinks, uint16_t onMs, uint16_t periodMs) {
  if (!blinks) blinks = 1;
  startFlash(r, g, b, (uint16_t)((blinks - 1) * periodMs + onMs), LED_COUNT, FlashKind::BLINK, blinks);
  flashCfg.onMs = onMs; flashCfg.periodMs = periodMs;
}
static const uint16_t SWEEP_FILL_MS = 1100, SWEEP_HOLD_MS = 400, SWEEP_FADE_MS = 500;
// 스누즈 색: 청록보다 초록 쪽으로 기운 민트색 (휴식 느낌)
static const uint8_t SNOOZE_R = 0, SNOOZE_G = 60, SNOOZE_B = 28;
// 스누즈 단계 표시: 민트가 단계 수만큼 깜빡임 (1 = 30분, 2 = 60분, 3 = 90분). 셀 수 있게 영점보다 느리게
void flashSnooze(uint8_t level) { startBlink(SNOOZE_R, SNOOZE_G, SNOOZE_B, level, 220, 450); }
void flashTare()    { startBlink(70, 70, 70, 2, 110, 220); }                     // 영점: 흰색 두 번 빠르게
void flashSaved()   { startFlash(70, 70, 70, 600); }                                // 보정·저장: 흰색 한 번
void flashError()   { startFlash(80, 0, 0, 600); }                                  // 실패: 빨강
void flashGoal()    { startFlash(90, 60, 0, SWEEP_FILL_MS + SWEEP_HOLD_MS + SWEEP_FADE_MS, LED_COUNT, FlashKind::SWEEP); }  // 오늘 합계 초기화: 금색이 한 바퀴 차오름

void oledWake(uint32_t now) { oledAwakeUntil = now + oledTimeoutMs; }
void oledPower(bool on) {
  if (!oledOk || on == oledOn) return;
  display.ssd1306_command(on ? SSD1306_DISPLAYON : SSD1306_DISPLAYOFF);
  oledOn = on;
}

// ---------------- 설정 저장 / 불러오기 ----------------
void loadSettings() {
  Preferences p;
  if (!p.begin("mokm", true)) return;
  det.cfg.remindMs   = (uint32_t)p.getUInt("remindMin", DEFAULT_REMIND_MIN) * 60000UL;
  det.cfg.drinkMinG  = p.getFloat("drinkMinG", DEFAULT_DRINK_MIN_G);
  batCal             = p.getFloat("batcal", 1.0f);
  oledTimeoutMs      = p.getUInt("oledSec", 30) * 1000UL;
  goalMl             = p.getUInt("goalMl", 2000);
  p.end();
}
void saveSetting(const char *key, float v) { Preferences p; p.begin("mokm", false); p.putFloat(key, v); p.end(); }
void saveSettingU(const char *key, uint32_t v) { Preferences p; p.begin("mokm", false); p.putUInt(key, v); p.end(); }

// ---------------- 로드셀 보조 ----------------
bool readAvgRaw(int n, int32_t &out, uint32_t timeoutMs = 6000) {
  int64_t sum = 0; int got = 0; uint32_t t0 = millis();
  while (got < n && millis() - t0 < timeoutMs) {
    if (hx.isReady()) { sum += hx.readRaw(); got++; }
    delay(2);
  }
  if (got < n / 2) return false;
  out = (int32_t)(sum / got);
  return true;
}
bool doTare() {
  int32_t avg;
  Serial.println("영점 측정 중... (움직이지 마세요)");
  if (!readAvgRaw(20, avg)) { Serial.println("HX711 응답 없음 (배선 확인: DOUT=GPIO7, PD_SCK=GPIO10, VCC=3V3)"); return false; }
  cal.offset = avg; filt.reset();
  Serial.printf("영점 완료: offset = %ld\n", (long)cal.offset);
  return true;
}
void doCalibrate(float knownG) {
  if (knownG <= 0) { Serial.println("사용법: c 360   (올려둔 물건의 무게 g)"); return; }
  int32_t avg;
  Serial.printf("%.1fg 측정 중...\n", knownG);
  if (!readAvgRaw(20, avg)) { Serial.println("HX711 응답 없음"); return; }
  float delta = (float)(avg - cal.offset);
  if (fabsf(delta) < 100) { Serial.println("변화가 너무 작음 → 영점(t)을 먼저 하고, 물건이 판 위에 올라가 있는지 확인"); return; }
  cal.countsPerGram = delta / knownG; filt.reset();
  calOk = cal.valid();
  Serial.printf("보정 완료: 1g = %.3f counts  (5kg·1mV/V 셀 이론값 ≈ 420, 1kg 셀 ≈ 2100. 훨씬 작으면 하중이 로드셀을 우회하는지 확인)\n", cal.countsPerGram);
  Serial.println("저장하려면 s");
  flashSaved();
}
void noiseTest() {
  if (!calOk) { Serial.println("보정 먼저 (t → c <g> → s)"); return; }
  Serial.println("잡음 테스트 100샘플... (판 위를 건드리지 마세요)");
  const int N = 100; static float v[N]; int got = 0; uint32_t t0 = millis();
  while (got < N && millis() - t0 < 20000) { if (hx.isReady()) v[got++] = cal.toGrams(hx.readRaw()); delay(2); }
  if (got < 20) { Serial.println("샘플 부족"); return; }
  double m = 0; float mn = v[0], mx = v[0];
  for (int i = 0; i < got; i++) { m += v[i]; mn = min(mn, v[i]); mx = max(mx, v[i]); }
  m /= got; double s = 0; for (int i = 0; i < got; i++) s += (v[i] - m) * (v[i] - m);
  s = sqrt(s / got);
  Serial.printf("평균 %.2fg | 표준편차 %.3fg | 최대-최소 %.2fg | %d샘플\n", m, s, mx - mn, got);
  Serial.printf("판정: %s  (목표: 표준편차<0.5g, p-p<2g)\n", (s < 0.5 && mx - mn < 2) ? "통과" : "개선 필요");
  Serial.printf("권장 drinkMinG ≥ %.1fg (표준편차의 10배 이상이면 안전). 현재 %.1fg\n", s * 10, det.cfg.drinkMinG);
}

// ---------------- 배터리 / USB ----------------
float readBatteryV() {
  uint32_t s = 0;
  for (int i = 0; i < 16; i++) { s += analogReadMilliVolts(PIN_BAT_ADC); delayMicroseconds(200); }
  return (s / 16.0f) * BAT_DIV_RATIO * batCal / 1000.0f;
}
float batteryPercent(float v) {            // 1셀 LiPo 방전 곡선 (대략)
  static const float V[] = {3.30f, 3.50f, 3.65f, 3.75f, 3.85f, 3.95f, 4.10f, 4.20f};
  static const float P[] = {0, 8, 20, 40, 60, 75, 90, 100};
  if (v <= V[0]) return 0;
  if (v >= V[7]) return 100;
  for (int i = 0; i < 7; i++) if (v <= V[i + 1]) return P[i] + (P[i + 1] - P[i]) * (v - V[i]) / (V[i + 1] - V[i]);
  return 100;
}
void pollBattery(uint32_t now) {
  static uint32_t last = 0; static bool first = true;
  if (!first && now - last < 5000) return;
  last = now;
  float v = readBatteryV();
  batV = first ? v : batV + 0.3f * (v - batV);
  first = false;
  batPct = batteryPercent(batV);
  usbPresent = digitalRead(PIN_VIN_DET) == HIGH;
  batLow  = batV < BAT_LOW_V;
  batCrit = batV < BAT_CRIT_V;
  static uint32_t lastWarn = 0;
  if (batLow && !usbPresent && now - lastWarn > 30000) { lastWarn = now; startFlash(60, 0, 0, 500, 3); }
}

// ---------------- 입력: 버튼 ----------------
void onShortPress(uint32_t now) {
  oledWake(now);
  bool empty = det.isLifted() || fabsf(filt.value()) < 15;
  if (empty) {
    if (doTare()) flashTare(); else flashError();
  } else {
    Serial.println("# 스누즈 입력: 버튼"); flashSnooze(det.snoozeMore(now));
  }
}
// 디바운스 (2026-11-26): 한 번 눌렀는데 두 번으로 읽히는 접점 튐(bounce)이 실측됨 →
//  ① 입력이 BTN_STABLE_MS 동안 같은 값이어야 상태 변경으로 인정
//  ② 버튼을 뗀 뒤 BTN_LOCKOUT_MS 동안은 새 누름을 무시
static const uint16_t BTN_STABLE_MS = 40, BTN_LOCKOUT_MS = 250;
void pollButton(uint32_t now) {
  static bool down = false, longDone = false, lastRaw = false;
  static uint32_t downAt = 0, rawSince = 0, releasedAt = 0;
  bool raw = digitalRead(PIN_TARE_BTN) == LOW;
  if (raw != lastRaw) { lastRaw = raw; rawSince = now; }
  bool b = (now - rawSince >= BTN_STABLE_MS) ? raw : down;   // 안정되기 전엔 이전 상태 유지

  if (b && !down) {
    if (now - releasedAt < BTN_LOCKOUT_MS) return;           // 방금 뗀 직후의 튐
    down = true; downAt = now; longDone = false;
  }
  if (b && down && !longDone && now - downAt >= TARE_LONG_MS) {
    longDone = true; det.resetToday(); Serial.println("오늘 합계 초기화"); flashGoal();
  }
  if (!b && down) { down = false; releasedAt = now; if (!longDone) onShortPress(now); }
}

// ---------------- 센서 폴링 ----------------
// IMU: 더블탭 스누즈는 2026-11-30 제거 (스누즈는 버튼으로만, 사용자 결정).
// 2026-11-30 구조 변경: 측정기를 물병에 붙임(부착형) → IMU 가 물병과 같이 움직이므로 다시 읽음.
// 지금은 측정용으로 상태만 갱신하고 r 실시간 출력에 tilt/gyro/acc 를 같이 찍음 (판정 연결은 측정 후 결정)
void pollImu(uint32_t now) {
  static uint32_t last = 0;
  if (!imuOk || now - last < 10) return;
  last = now;
  motion.update(now);
}

// r 실시간 출력 줄 끝에 IMU 값을 붙임 (IMU 없으면 줄바꿈만)
void printImuFields() {
  if (imuOk) {
    const MotionState &m = motion.state();
    Serial.printf(" tilt:%.1f gyro:%.1f acc:%.3f still:%d drink:%d inv:%d", m.tiltDeg, m.gyroDps, m.accG, m.still, m.drinkPose, m.inverted);
  }
  Serial.println();
}

void pollLoadCell(uint32_t now) {
  if (!hx.isReady()) return;
  lastRaw = hx.readRaw();
  if (!calOk) { if (streamOut) { Serial.printf("raw:%ld", (long)lastRaw); printImuFields(); } return; }

  float g = cal.toGrams(lastRaw);
  float f = filt.update(g, now);
  bool st = filt.isStable(now);
  det.update(now, f, st, filt.stableValue(), nullptr);       // 스탠드 방식: IMU 자세 판정은 사용하지 않음

  // 빈 받침대 자동 0점: 들려 있고(LIFTED) 5초 이상 안정이며 |값| ≤ 6g 일 때만
  if (autoZero && det.isLifted() && st && filt.stableForMs(now) >= 5000) {
    float z = filt.stableValue();
    if (fabsf(z) <= 6.0f && fabsf(z) >= 0.3f) {
      cal.offset += (int32_t)lroundf(z * cal.countsPerGram);
      filt.reset();
      Serial.printf("# 자동 0점: %.2fg 보정\n", z);
    }
  }
  if (streamOut) { Serial.printf("raw:%ld grams:%.2f filt:%.2f stable:%d", (long)lastRaw, g, f, st ? 20 : 0); printImuFields(); }
}

// ---------------- 이벤트 ----------------
void pollEvents(uint32_t now) {
  DrinkEvent e;
  while (det.pollEvent(e)) {
    if (!streamOut) {
      Serial.printf("EVT,%lu,%s,%.1f,%.1f,%.0f\n", (unsigned long)e.ms, DrinkDetector::name(e.type),
                    e.grams, det.baseline(), det.todayMl());
    } else {
      if (e.type == DEvt::SNOOZE) Serial.printf("# EVT SNOOZE %.0f분 (오늘 %.0f)\n", e.grams, det.todayMl());
      else Serial.printf("# EVT %s %.1fg (오늘 %.0f)\n", DrinkDetector::name(e.type), e.grams, det.todayMl());
    }
    if (e.type == DEvt::DRANK) { led.celebrate(now); if (oledOk) ui.onDrank((uint16_t)e.grams, now); }
    if (e.type == DEvt::DRANK || e.type == DEvt::LIFT || e.type == DEvt::PUTDOWN || e.type == DEvt::REFILL ||
        e.type == DEvt::REMIND || e.type == DEvt::SNOOZE || e.type == DEvt::READY) oledWake(now);
    // TODO(BLE): 여기서 e 를 앱으로 전송 (type, grams, ms)
  }
}

// ---------------- OLED ----------------
void updateOled(uint32_t now) {
  static uint32_t lastFrame = 0;
  if (!oledOk) return;
  bool want = !calOk || oledTimeoutMs == 0 || now < oledAwakeUntil;
  if (!want) { oledPower(false); return; }
  oledPower(true);
  if (now - lastFrame < 100) return;       // 약 10fps (I2C 전송이 한 번에 ~25ms 걸림)
  lastFrame = now;
  if (!calOk) {
    display.clearDisplay(); display.setTextSize(1); display.setTextColor(SSD1306_WHITE);
    display.setCursor(0, 0);
    display.println("CALIBRATION NEEDED"); display.println();
    display.println("1) empty stand: t");
    display.println("2) put weight : c 360");
    display.println("3) save       : s");
    display.display();
    return;
  }
  model.elapsedSec    = det.elapsedMs(now) / 1000;
  model.remindSec     = det.cfg.remindMs / 1000;
  float t = det.todayMl(); model.todayMl = (uint16_t)(t > 65000 ? 65000 : t);
  model.goalMl        = goalMl;
  model.lifted        = det.isLifted();
  model.empty         = det.isEmpty();
  model.reminder      = det.reminderActive(now);
  model.snoozed       = det.snoozed(now);
  model.snoozeLeftSec = det.snoozeLeftMs(now) / 1000;
  ui.draw(model, now);
}

// ---------------- LED ----------------
void drawFlash(uint32_t now) {
  strip.clear();
  const Flash &f = flashCfg;
  uint32_t t = now - f.start;
  if (f.kind == FlashKind::BLINK) {                 // 켜짐 110ms / 꺼짐 110ms 를 blinks 번
    if (t / f.periodMs < f.blinks && (t % f.periodMs) < f.onMs)
      for (int i = 0; i < LED_COUNT; i++) strip.setPixelColor(i, f.r, f.g, f.b);
  } else if (f.kind == FlashKind::SWEEP) {          // 0번 LED 부터 시계 방향으로 한 바퀴 차오름 → 유지 → 서서히 꺼짐
    int lit; uint16_t scale = 256;
    if (t < SWEEP_FILL_MS) lit = 1 + (int)((uint32_t)(LED_COUNT - 1) * t / SWEEP_FILL_MS);
    else {
      lit = LED_COUNT;
      uint32_t ft = t - SWEEP_FILL_MS;
      if (ft > SWEEP_HOLD_MS) { ft -= SWEEP_HOLD_MS; scale = ft >= SWEEP_FADE_MS ? 0 : 256 - (256 * ft) / SWEEP_FADE_MS; }
    }
    for (int i = 0; i < lit; i++) {
      uint16_t s = scale;
      if (t < SWEEP_FILL_MS && i == lit - 1) s = min<uint16_t>(256, s * 3 / 2);   // 앞머리
      else if (t < SWEEP_FILL_MS) s = s * 2 / 3;                              // 지나온 자리는 조금 어둡게
      strip.setPixelColor(i, (f.r * s) >> 8, (f.g * s) >> 8, (f.b * s) >> 8);
    }
  } else {
    uint8_t n = f.n;
    if (n >= LED_COUNT) for (int i = 0; i < LED_COUNT; i++) strip.setPixelColor(i, f.r, f.g, f.b);
    else for (int i = 0; i < n; i++) strip.setPixelColor((i * LED_COUNT) / n, f.r, f.g, f.b);
  }
  strip.show();
}
// 스누즈 중: 알림 색 대신 민트색이 아주 천천히 숨쉼 (6초 주기, 밝기 35~100%)
void drawSnoozeCalm(uint32_t now) {
  float ph = (now % 6000) / 6000.0f;
  float k = 0.35f + 0.65f * (0.5f - 0.5f * cosf(ph * 2.0f * PI));
  for (int i = 0; i < LED_COUNT; i++) strip.setPixelColor(i, SNOOZE_R * k, SNOOZE_G * k, SNOOZE_B * k);
  strip.show();
}
void drawCharging(uint32_t now) {         // 충전 중: 은은한 초록 3개가 천천히 회전 (전류 ≈ 2mA 이하)
  strip.clear();
  int head = (now / 140) % LED_COUNT;
  strip.setPixelColor(head, 0, 12, 0);
  strip.setPixelColor((head + LED_COUNT - 1) % LED_COUNT, 0, 6, 0);
  strip.setPixelColor((head + LED_COUNT - 2) % LED_COUNT, 0, 3, 0);
  strip.show();
}
void drawNeedCal(uint32_t now) {          // 보정 필요: 첫 LED 빨강 깜빡임
  strip.clear();
  if ((now / 500) % 2 == 0) strip.setPixelColor(0, 60, 0, 0);
  strip.show();
}
void drawOff() { strip.clear(); strip.show(); }

void updateLed(uint32_t now) {
  static uint32_t last = 0, lastOffShown = 0;
  bool reminder = calOk && det.reminderActive(now);
  bool snoozing = calOk && det.snoozed(now) && !det.isLifted() && !det.isEmpty();
  bool animating = reminder || snoozing || usbPresent || !calOk || now < flashCfg.until;
  uint32_t period = animating ? 33 : 500;
  if (now - last < period) return;
  last = now;

  if (now < flashCfg.until) { drawFlash(now); return; }
  if (batCrit && !usbPresent) { if (now - lastOffShown > 5000) { drawOff(); lastOffShown = now; } return; }
  if (!calOk) { drawNeedCal(now); return; }
  if (usbPresent) { drawCharging(now); return; }

  if (snoozing) { drawSnoozeCalm(now); return; }
  LedMode lm = det.isLifted() ? LedMode::OFF : (det.isEmpty() ? LedMode::EMPTY : LedMode::NORMAL);
  led.render(det.progress(now), reminder, lm, now);
}

// ---------------- 상태줄 ----------------
void printStatus(uint32_t now, bool force = false) {
  static uint32_t last = 0;
  if (!force && (streamOut || now - last < 5000)) return;
  last = now;
  uint32_t s = det.elapsedMs(now) / 1000;
  Serial.printf("# %-9s w=%7.1f base=%7.1f | 경과 %lu:%02lu:%02lu (%.0f%%) | 오늘 %.0f | 배터리 %.2fV %.0f%%%s%s%s%s\n",
                DrinkDetector::name(det.state()), filt.value(), det.baseline(),
                (unsigned long)(s / 3600), (unsigned long)((s / 60) % 60), (unsigned long)(s % 60),
                det.progress(now) * 100, det.todayMl(), batV, batPct,
                usbPresent ? " | USB충전" : "", det.reminderActive(now) ? " | 알림!" : "",
                det.snoozed(now) ? " | 스누즈" : "", batLow ? " | 저전압" : "");
}

// ---------------- 시리얼 명령 ----------------
void help() {
  Serial.println(F("명령: t 영점 | c <g> 보정 | s 저장 | l 불러오기 | r 실시간 출력 | n 잡음 테스트"));
  Serial.println(F("      m <분> 알림 | d <g> 마심 최소량 | w <ms> 안정 시간 | z 자동 0점 | e 빈 텀블러 | x 오늘 초기화"));
  Serial.println(F("      L IMU 기준 자세 | b <V> 배터리 보정 | o <초> OLED 시간 | g <ml> 목표 | p 상태 | v <1~5> 링 효과 보기 | h 도움말"));
}
void printCal() { Serial.printf("보정: offset=%ld, cpg=%.3f, 빈 텀블러=%.1fg\n", (long)cal.offset, cal.countsPerGram, cal.emptyBottleG); }

void handleSerial(uint32_t now) {
  if (!Serial.available()) return;
  String line = Serial.readStringUntil('\n'); line.trim();
  if (!line.length()) return;
  char c = line[0];
  String arg = line.substring(1); arg.trim();
  switch (c) {
    case 't': if (doTare()) flashTare(); else flashError(); break;
    case 'c': doCalibrate(arg.toFloat()); break;
    case 's': cal.save(); Serial.print("저장됨: "); printCal(); flashSaved(); break;
    case 'l': calOk = cal.load(); printCal(); break;
    case 'r': streamOut = !streamOut; Serial.printf("실시간 출력 %s\n", streamOut ? "ON" : "OFF"); break;
    case 'n': noiseTest(); break;
    case 'm': { long mins = max(1L, arg.toInt()); det.cfg.remindMs = mins * 60000UL; saveSettingU("remindMin", mins); Serial.printf("알림 %ld분 (저장됨)\n", mins); break; }
    case 'd': { float v = arg.toFloat(); if (v >= 2) { det.cfg.drinkMinG = v; saveSetting("drinkMinG", v); Serial.printf("마심 최소량 = %.1fg (저장됨)\n", v); } else Serial.println("사용법: d 8"); break; }
    case 'w': { long v = arg.toInt(); if (v >= 500) { filt.stableMs = v; Serial.printf("안정 판정 시간 = %ldms\n", v); } else Serial.println("사용법: w 3000 (500 이상)"); break; }
    case 'z': autoZero = !autoZero; Serial.printf("자동 0점 %s\n", autoZero ? "ON" : "OFF"); break;
    case 'e':
      if (!det.hasBaseline()) Serial.println("아직 안정 무게 없음 (빈 텀블러를 올리고 안정될 때까지 기다리세요)");
      else { cal.emptyBottleG = det.baseline(); cal.save(); det.setEmptyWeight(cal.emptyBottleG); Serial.printf("빈 텀블러 무게 = %.1fg 저장\n", cal.emptyBottleG); }
      break;
    case 'x': det.resetToday(); Serial.println("오늘 합계 초기화"); flashGoal(); break;
    case 'v': {   // 링 효과 미리보기 (값은 바뀌지 않음)
      int k = arg.toInt();
      if      (k == 1) flashTare();
      else if (k == 2) { static uint8_t lv = 0; lv = lv % 3 + 1; flashSnooze(lv); }   // 부를 때마다 1→2→3 번 깜빡임
      else if (k == 3) flashGoal();
      else if (k == 4) flashSaved();
      else if (k == 5) flashError();
      else Serial.println("사용법: v 1 영점 | v 2 스누즈 | v 3 합계 초기화 | v 4 저장 | v 5 실패");
      break;
    }
    case 'L': if (imuOk) Serial.println(motion.calibrate(true) ? "IMU 기준 자세 저장" : "움직임 감지 → 다시"); else Serial.println("IMU 없음"); break;
    case 'b': {
      float v = arg.toFloat();
      if (v > 2.5f && v < 4.5f) {
        float raw = readBatteryV() / batCal;
        batCal = v / raw; saveSetting("batcal", batCal); batV = v;
        Serial.printf("배터리 보정 계수 = %.3f (저장됨)\n", batCal);
      } else Serial.println("사용법: b 3.92  (멀티미터로 잰 배터리 전압)");
      break;
    }
    case 'o': { long v = arg.toInt(); if (v >= 0) { oledTimeoutMs = v * 1000UL; saveSettingU("oledSec", v); oledWake(now); Serial.printf("OLED 켜 두는 시간 = %lds %s(저장됨)\n", v, v == 0 ? "(항상 켜짐) " : ""); } else Serial.println("사용법: o 30  (0 = 항상 켜짐)"); break; }
    case 'g': { long v = arg.toInt(); if (v >= 200) { goalMl = v; saveSettingU("goalMl", v); ble.setGoal(goalMl); Serial.printf("하루 목표 %ldml (저장됨)\n", v); } else Serial.println("사용법: g 2000"); break; }
    case 'p': printStatus(now, true); break;
    case 'h': help(); break;
    default: break;
  }
}

// ---------------- setup / loop ----------------
void setup() {
  Serial.begin(115200);
  Serial.setTimeout(30);
  delay(1200);
  setCpuFrequencyMhz(80);                       // 전력 절약 (HX711 10SPS·I2C·WS2812B 모두 80MHz 로 충분)
  pinMode(PIN_STATUS_LED, OUTPUT); statusLed(false);
  pinMode(PIN_TARE_BTN, INPUT_PULLUP);
  pinMode(PIN_VIN_DET, INPUT);                  // GPIO20 은 리셋 시 내부 풀업이 켜져 있으므로 INPUT 으로 풀업 해제
  Wire.begin(PIN_I2C_SDA, PIN_I2C_SCL, I2C_FREQ_HZ);
  hx.begin(PIN_HX711_DT, PIN_HX711_SCK);
  strip.begin(); strip.clear(); strip.show();
  led.begin(&strip);
  // OLED 는 선택 부품. Adafruit_SSD1306::begin() 은 화면이 없어도 true 를 돌려주므로
  // I2C 주소가 실제로 응답할 때만 사용 (없으면 화면 갱신을 아예 건너뜀 → 루프 지연·전력 낭비 방지)
  Wire.beginTransmission(I2C_ADDR_OLED);
  bool oledPresent = (Wire.endTransmission() == 0);
  oledOk = oledPresent && display.begin(SSD1306_SWITCHCAPVCC, I2C_ADDR_OLED);
  if (oledOk) { display.setTextWrap(false); ui.begin(&display); oledWake(millis()); }

  Serial.println("\n=== 목말람 통합 펌웨어 (rev Z 배선) ===");
  Serial.printf("핀: HX711 DOUT=%d SCK=%d | I2C SDA=%d SCL=%d | INT=%d | LED DIN=%d | BAT=%d | VIN_DET=%d | TARE=%d\n",
                PIN_HX711_DT, PIN_HX711_SCK, PIN_I2C_SDA, PIN_I2C_SCL, PIN_MPU_INT, PIN_LED_DIN, PIN_BAT_ADC, PIN_VIN_DET, PIN_TARE_BTN);

  calOk = cal.load();
  loadSettings();
  det.cfg.liftThresholdG = LIFT_G;
  det.cfg.liftHystG = LIFT_HYST_G;
  filt.stableMs = STABLE_MS;
  if (calOk) {
    printCal();
    if (cal.emptyBottleG >= 0) det.setEmptyWeight(cal.emptyBottleG);
  } else {
    Serial.println("보정값 없음 → 받침대를 비우고 t, 무게를 아는 물건을 올리고 c <g>, 그다음 s");
  }

  imuOk = motion.begin(Wire, I2C_ADDR_MPU);
  Serial.printf("OLED: %s\n", oledOk ? "OK (0x3C)" : "없음 → 화면 없이 동작 (LED 링·시리얼만 사용)");
  Serial.printf("IMU: %s\n", imuOk ? "OK (측정용: r 출력에 tilt 표시)" : "없음");

  det.begin(millis());
  ble.begin(goalMl, [](uint16_t ml) { goalMl = ml; saveSettingU("goalMl", ml); Serial.printf("# 앱에서 목표 변경: %uml\n", ml); });
  Serial.println("BLE: 광고 시작 (기기 이름 \"mokm\")");
  pollBattery(millis());
  Serial.printf("배터리 %.2fV (%.0f%%)  USB충전=%d\n", batV, batPct, usbPresent);
  Serial.printf("알림 %lu분, 마심 최소량 %.1fg, 안정 판정 %lums\n",
                (unsigned long)(det.cfg.remindMs / 60000UL), det.cfg.drinkMinG, (unsigned long)filt.stableMs);
  help();
  Serial.println("EVT,ms,event,grams,baseline,todayMl");
}

void loop() {
  uint32_t now = millis();
  handleSerial(now);
  pollButton(now);
  pollImu(now);
  pollLoadCell(now);
  pollEvents(now);
  ble.update(now, det.todayMl(), det.elapsedMs(now) / 1000);
  pollBattery(now);
  updateLed(now);
  updateOled(now);
  printStatus(now);
  statusLed(!calOk && ((now / 500) % 2 == 0));   // 보정 전: 보드 LED 깜빡임
}
