// =====================================================================
//  10_wiring_diagnostic : 배선 진단 (ESP32-C3 SuperMini)
//  "어느 핀에 무엇이 연결돼 있는가"를 핀을 직접 건드려서 알아냅니다.
//
//  준비: 모듈을 평소처럼 연결한 채로 업로드, 시리얼 모니터 115200, 줄바꿈(Newline)
//  명령
//    a : 전체 진단 (p → h → i 순서)
//    p : 핀 상태  (각 핀이 떠 있는지 / HIGH로 눌려 있는지 / LOW로 눌려 있는지)
//    c : 핀끼리 연결(쇼트/점퍼) 검사  ※ 모듈이 꽂힌 상태에서도 안전한 짧은 펄스
//    h : HX711 자동 탐색 (어느 핀이 DT, 어느 핀이 SCK인지 찾음)
//    d <DT> <SCK> : 지정한 두 핀으로 HX711 직접 시험.  예) d 3 4
//    l : 찾은 HX711 핀으로 raw 값 실시간 30회 출력
//    i : I2C 장치 탐색 (OLED 0x3C, MPU-6050 0x68) → 어느 핀이 SDA/SCL인지
//  ※ GPIO9(BOOT), GPIO18/19(USB)는 건드리지 않습니다.
// =====================================================================
#include <Arduino.h>
#include <Wire.h>

const int PINS[] = {0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 20, 21};
const int NP = sizeof(PINS) / sizeof(PINS[0]);
int foundDT = -1, foundSCK = -1;

enum { ST_OK = 0, ST_NO_READY = 1, ST_SCK_BAD = 2, ST_DATA_BAD = 3 };
struct HxResult { int status; int32_t raw; };

void releaseAll() { for (int i = 0; i < NP; i++) pinMode(PINS[i], INPUT); }

// ---------- HX711 한 번 읽어보기 ----------
HxResult hxTry(int dt, int sck, uint32_t waitMs = 130) {
  HxResult r{ST_OK, 0};
  pinMode(sck, OUTPUT); digitalWrite(sck, LOW);
  pinMode(dt, INPUT_PULLUP);
  uint32_t t0 = millis(); bool ready = false;
  while (millis() - t0 < waitMs) {
    if (!digitalRead(dt)) { ready = true; break; }
    delayMicroseconds(200);
  }
  if (!ready) { r.status = ST_NO_READY; pinMode(dt, INPUT); pinMode(sck, INPUT); return r; }
  uint32_t v = 0;
  noInterrupts();
  for (int i = 0; i < 24; i++) {
    digitalWrite(sck, HIGH); delayMicroseconds(2);
    v = (v << 1) | (digitalRead(dt) ? 1 : 0);
    digitalWrite(sck, LOW); delayMicroseconds(2);
  }
  digitalWrite(sck, HIGH); delayMicroseconds(2);   // 25번째 펄스 = 채널A 게인128
  digitalWrite(sck, LOW);  delayMicroseconds(5);
  interrupts();
  bool dtHigh = digitalRead(dt);                  // 정상이면 읽은 직후 DT가 HIGH로 올라감
  pinMode(dt, INPUT); pinMode(sck, INPUT);
  if (!dtHigh) { r.status = ST_SCK_BAD; return r; }
  v &= 0xFFFFFF;
  if (v == 0 || v == 0xFFFFFF) { r.status = ST_DATA_BAD; r.raw = (v == 0) ? 0 : -1; return r; }
  if (v & 0x800000) v |= 0xFF000000;
  r.raw = (int32_t)v;
  return r;
}

const char *stText(int s) {
  switch (s) {
    case ST_OK: return "정상";
    case ST_NO_READY: return "DT가 LOW로 내려오지 않음 (HX711 전원/DT 선 문제)";
    case ST_SCK_BAD: return "DT가 계속 LOW (SCK 선이 안 닿았거나 DT가 GND에 닿음)";
    default: return "데이터가 0 또는 -1 고정 (통신 불안정)";
  }
}

// ---------- p : 핀 상태 ----------
bool baseFloating[32];
void pinStates(bool verbose = true) {
  if (verbose) Serial.println("\n=== [p] 핀 상태 (풀업/풀다운으로 확인) ===");
  for (int i = 0; i < NP; i++) {
    int p = PINS[i];
    pinMode(p, INPUT_PULLUP);   delay(5); int hi = digitalRead(p);
    pinMode(p, INPUT_PULLDOWN); delay(5); int lo = digitalRead(p);
    pinMode(p, INPUT);
    const char *s;
    baseFloating[p] = false;
    if (hi == 1 && lo == 0)      { s = "떠 있음 (아무것도 안 눌러줌: 미연결이거나 수신 대기 상태)"; baseFloating[p] = true; }
    else if (hi == 1 && lo == 1) s = "HIGH로 눌려 있음 (3V3 또는 외부 풀업/출력)";
    else if (hi == 0 && lo == 0) s = "LOW로 눌려 있음 (GND 또는 장치가 LOW 출력)";
    else                         s = "값이 흔들림 (출력 중이거나 잡음)";
    if (verbose) Serial.printf("GPIO%-2d : %s\n", p, s);
  }
  if (verbose) Serial.println("→ 사용 중인 핀이 '떠 있음'이면 그 선이 모듈에 안 닿았을 가능성이 있습니다.\n  (단, 센서는 신호를 요청할 때만 구동해서 평소엔 떠 보일 수 있음)");
}

// ---------- c : 핀끼리 연결 ----------
void continuity() {
  Serial.println("\n=== [c] 핀↔핀 연결(점퍼/쇼트) 검사 ===");
  pinStates(false);
  int found = 0;
  for (int a = 0; a < NP; a++) {
    for (int b = 0; b < NP; b++) {
      if (a == b) continue;
      int pa = PINS[a], pb = PINS[b];
      if (!baseFloating[pb]) continue;   // B가 이미 외부에 눌려 있으면 판단 불가
      if (pa > pb) continue;             // 쌍은 한 번만
      pinMode(pb, INPUT_PULLDOWN); pinMode(pa, OUTPUT);
      digitalWrite(pa, HIGH); delayMicroseconds(300); int h = digitalRead(pb);
      pinMode(pb, INPUT_PULLUP);
      digitalWrite(pa, LOW);  delayMicroseconds(300); int l = digitalRead(pb);
      pinMode(pa, INPUT); pinMode(pb, INPUT);
      if (h == 1 && l == 0) { Serial.printf("GPIO%d ⟷ GPIO%d 가 전기적으로 연결됨\n", pa, pb); found++; }
    }
  }
  if (!found) Serial.println("연결된 핀 쌍 없음 (ESP32 핀끼리는 서로 쇼트 없음. 모듈 쪽 선은 'h','i'로 확인)");
  releaseAll();
}

// ---------- h : HX711 탐색 ----------
void hxScan() {
  Serial.println("\n=== [h] HX711 DT/SCK 자동 탐색 (약 20초) ===");
  foundDT = foundSCK = -1;
  int bestStatus[2] = {0, 0}; int cntReadyNoClock = 0;
  for (int i = 0; i < NP; i++) {
    for (int j = 0; j < NP; j++) {
      if (i == j) continue;
      int dt = PINS[i], sck = PINS[j];
      HxResult r = hxTry(dt, sck, 130);
      if (r.status == ST_OK) {
        Serial.printf("★ 발견: DT=GPIO%d, SCK=GPIO%d, raw=%ld\n", dt, sck, (long)r.raw);
        if (foundDT < 0) { foundDT = dt; foundSCK = sck; }
      } else if (r.status == ST_SCK_BAD) {
        Serial.printf("  (참고) GPIO%d 가 LOW로 눌려 있음, SCK 후보 GPIO%d 로는 클럭이 안 먹음\n", dt, sck);
        cntReadyNoClock++;
      }
    }
  }
  releaseAll();
  if (foundDT >= 0) {
    Serial.printf("\n결과: HX711이 응답합니다 → DT=GPIO%d, SCK=GPIO%d\n", foundDT, foundSCK);
    Serial.println("이 값이 사용 중인 스케치의 핀 번호와 같은지 확인하세요.");
    Serial.println("  00~08 스케치: DT=3, SCK=4 / 09 최종 펌웨어: DT=7, SCK=10");
    Serial.println("'l' 로 raw 값을 실시간으로 볼 수 있습니다.");
  } else {
    Serial.println("\n결과: 어떤 핀 조합에서도 HX711 응답이 없습니다.");
    Serial.println("→ 거의 확실히 HX711 보드의 전원(VCC=3V3, GND) 문제이거나 DT/SCK 선이 ESP32에 안 닿았습니다.");
    Serial.println("  1) HX711 VCC 를 3V3 핀에, GND 를 GND 핀에 다시 꽂기 (헐거운 점퍼선 확인)");
    Serial.println("  2) 멀티미터가 있으면 HX711 VCC–GND 사이 전압이 3.3V 인지 측정");
    Serial.println("  3) 보드가 불량이면 다른 HX711 로 교체");
    if (cntReadyNoClock) Serial.println("  (일부 핀이 LOW 로 눌려 있었으나 HX711 로 확인되지 않음)");
  }
}

// ---------- d : 지정 핀 시험 ----------
void hxDirect(int dt, int sck) {
  Serial.printf("\n=== [d] DT=GPIO%d, SCK=GPIO%d 시험 (5회) ===\n", dt, sck);
  int okc = 0;
  for (int k = 0; k < 5; k++) {
    HxResult r = hxTry(dt, sck, 300);
    if (r.status == ST_OK) { okc++; Serial.printf("  %d: raw=%ld\n", k + 1, (long)r.raw); }
    else Serial.printf("  %d: 실패 - %s\n", k + 1, stText(r.status));
    delay(120);
  }
  if (okc) { foundDT = dt; foundSCK = sck; }
  Serial.printf("→ %d/5 성공\n", okc);
}

// ---------- l : 실시간 ----------
void hxLive() {
  if (foundDT < 0) { Serial.println("먼저 h 또는 d 로 핀을 찾으세요."); return; }
  Serial.printf("\n=== [l] 실시간 DT=GPIO%d SCK=GPIO%d (로드셀을 눌러보세요) ===\n", foundDT, foundSCK);
  int32_t mn = INT32_MAX, mx = INT32_MIN; int n = 0;
  for (int k = 0; k < 30; k++) {
    HxResult r = hxTry(foundDT, foundSCK, 300);
    if (r.status == ST_OK) { Serial.printf("raw=%ld\n", (long)r.raw); mn = min(mn, r.raw); mx = max(mx, r.raw); n++; }
    else Serial.printf("실패 - %s\n", stText(r.status));
  }
  if (n) {
    Serial.printf("최소 %ld, 최대 %ld, 변동폭 %ld\n", (long)mn, (long)mx, (long)(mx - mn));
    if (mx - mn < 200) Serial.println("→ 거의 안 움직임. 눌렀는데도 변동이 작으면 로드셀 4선(E+,E-,A+,A-) 또는 마운트 확인");
    else Serial.println("→ 값이 움직임. 센서 쪽은 정상 통신 중");
  }
}

// ---------- i : I2C ----------
bool probe(int sda, int scl, uint8_t addr) {
  Wire.end();
  if (!Wire.begin(sda, scl, 100000)) return false;
  Wire.setTimeOut(5);
  Wire.beginTransmission(addr);
  bool ok = (Wire.endTransmission() == 0);
  return ok;
}
void i2cScan() {
  Serial.println("\n=== [i] I2C 탐색 (OLED 0x3C/0x3D, MPU 0x68/0x69) ===");
  const uint8_t addrs[] = {0x3C, 0x3D, 0x68, 0x69};
  int hit = 0;
  for (int i = 0; i < NP; i++) for (int j = 0; j < NP; j++) {
    if (i == j) continue;
    for (uint8_t a : addrs) {
      if (probe(PINS[i], PINS[j], a)) {
        const char *who = (a == 0x3C || a == 0x3D) ? "OLED" : "MPU-6050";
        Serial.printf("★ 0x%02X (%s) 응답: SDA=GPIO%d, SCL=GPIO%d\n", a, who, PINS[i], PINS[j]);
        hit++;
      }
    }
  }
  Wire.end(); releaseAll();
  if (!hit) Serial.println("I2C 장치 응답 없음 → OLED/MPU 의 VCC, GND, SDA, SCL 선 확인 (풀업 저항 포함)");
  else Serial.println("09 최종 펌웨어 기준: SDA=GPIO4, SCL=GPIO5");
}

void help() {
  Serial.println("\n명령: a(전체) p(핀상태) c(핀↔핀 연결) h(HX711 탐색) d <DT> <SCK> l(실시간) i(I2C) ?");
}

void setup() {
  Serial.begin(115200);
  delay(1500);
  releaseAll();
  Serial.println("\n=== 10 Wiring diagnostic ===");
  help();
}

void loop() {
  if (!Serial.available()) return;
  String line = Serial.readStringUntil('\n'); line.trim();
  if (!line.length()) return;
  char c = line[0];
  if (c == 'a') { pinStates(); hxScan(); i2cScan(); }
  else if (c == 'p') pinStates();
  else if (c == 'c') continuity();
  else if (c == 'h') hxScan();
  else if (c == 'l') hxLive();
  else if (c == 'i') i2cScan();
  else if (c == 'd') {
    int dt = -1, sck = -1;
    if (sscanf(line.c_str() + 1, "%d %d", &dt, &sck) == 2) hxDirect(dt, sck);
    else Serial.println("사용법: d <DT핀> <SCK핀>   예) d 3 4");
  }
  else help();
}
