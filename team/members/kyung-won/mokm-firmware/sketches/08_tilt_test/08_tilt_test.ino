// =====================================================================
//  08_tilt_test : MPU-6050 (SY-104 / GY-521 계열) 기울기 감지 테스트
//  ESP32-C3 SuperMini · 라이브러리 설치 필요 없음 (Wire 만 사용)
//
//  왜 라이브러리 없이?
//   저가 MPU-6050 모듈 중에는 칩 ID(WHO_AM_I)가 0x68 이 아닌 호환칩이 많습니다.
//   Adafruit 라이브러리는 0x68 이 아니면 begin() 이 실패하므로,
//   여기서는 레지스터를 직접 읽어 어떤 칩이든 테스트할 수 있게 했습니다.
//
//  배선  MPU 모듈      ESP32-C3 SuperMini
//        VCC      →   3V3
//        GND      →   GND
//        SCL      →   GPIO7
//        SDA      →   GPIO6
//        INT, AD0, XDA, XCL → 연결 안 함 (AD0 를 3V3 에 연결하면 주소가 0x69)
//
//  사용법 (시리얼 모니터 115200, 줄 끝: '줄 바꿈')
//   1) 모듈을 책상에 평평하게 두고 리셋 → 2초간 건드리지 않기 (자이로 영점)
//   2) z 또는 BOOT 버튼 → 지금 자세를 '0°' 기준으로 저장
//   3) 기울여 보면서 값 확인.  p → 시리얼 플로터 모드
//
//  명령: z 기준 저장 | p 플로터/텍스트 전환 | v PC 뷰어 스트림 | s 정지 잡음 측정(5초) | c 자이로 영점 다시 | h 도움말
//
//  그래프 + 3D 구 뷰어: 같은 폴더의 08_tilt_viewer.html 을 Chrome/Edge 로 열고 [연결] 을 누르세요.
//   (Arduino IDE 의 시리얼 모니터는 닫아야 합니다. 포트를 한 번에 하나만 쓸 수 있습니다)
// =====================================================================
#include <Wire.h>

// ---------- 핀 (Mok-m-alarm 공통 핀맵과 동일) ----------
#define PIN_SDA        6
#define PIN_SCL        7
#define PIN_STATUS_LED 8     // 보드 파란 LED (LOW = 켜짐)
#define PIN_BOOT_BTN   9     // 보드 BOOT 버튼 (누르면 LOW)

// ---------- 판정 기준 (자유롭게 바꿔서 실험) ----------
const float LEVEL_DEG     = 5;     // 이 각도 미만 = 수평
const float DRINK_DEG     = 45;    // 마시는 자세
const float POUR_DEG      = 115;   // 거꾸로 (붓기)
const uint32_t DRINK_HOLD = 600;   // ms, 이 시간 이상 유지해야 인정
const uint32_t POUR_HOLD  = 1500;
const float STILL_DPS     = 5;     // 이보다 느리면 '정지'
const float COMP_K        = 0.98f; // 상보필터: 자이로 98% + 가속도 2%

// ---------- MPU-6050 레지스터 ----------
const uint8_t REG_SMPLRT_DIV = 0x19, REG_CONFIG = 0x1A, REG_GYRO_CFG = 0x1B, REG_ACCEL_CFG = 0x1C;
const uint8_t REG_ACCEL_OUT = 0x3B, REG_PWR_MGMT_1 = 0x6B, REG_WHO_AM_I = 0x75;
const float ACC_LSB_PER_G  = 16384.0f;  // ±2g
const float GYRO_LSB_PER_DPS = 65.5f;   // ±500 dps
const float RAD2DEG = 57.29578f;

uint8_t mpuAddr = 0;
float gBias[3] = {0, 0, 0};
float ref[3] = {0, 0, 1};               // 기준 자세의 중력 방향
float lp[3]  = {0, 0, 1};               // 저역통과한 가속도 (기울기 계산용)
float fusedRoll = 0, fusedPitch = 0;
bool plotter = false;
bool viewer = false;                    // true 면 PC 뷰어(08_tilt_viewer.html)용 데이터 스트림 출력
uint32_t drinkStart = 0, pourStart = 0;

struct Raw { float ax, ay, az, gx, gy, gz, tempC; };

// ---------- I2C 도우미 ----------
bool writeReg(uint8_t reg, uint8_t val) {
  Wire.beginTransmission(mpuAddr);
  Wire.write(reg); Wire.write(val);
  return Wire.endTransmission() == 0;
}
bool readRegs(uint8_t reg, uint8_t *buf, uint8_t n) {
  Wire.beginTransmission(mpuAddr);
  Wire.write(reg);
  if (Wire.endTransmission(false) != 0) return false;
  if (Wire.requestFrom(mpuAddr, n) != n) return false;
  for (uint8_t i = 0; i < n; i++) buf[i] = Wire.read();
  return true;
}
bool readRaw(Raw &r) {
  uint8_t b[14];
  if (!readRegs(REG_ACCEL_OUT, b, 14)) return false;
  auto s16 = [&](int i) { return (int16_t)((b[i] << 8) | b[i + 1]); };
  r.ax = s16(0) / ACC_LSB_PER_G;  r.ay = s16(2) / ACC_LSB_PER_G;  r.az = s16(4) / ACC_LSB_PER_G;
  r.tempC = s16(6) / 340.0f + 36.53f;
  r.gx = s16(8) / GYRO_LSB_PER_DPS - gBias[0];
  r.gy = s16(10) / GYRO_LSB_PER_DPS - gBias[1];
  r.gz = s16(12) / GYRO_LSB_PER_DPS - gBias[2];
  return true;
}

const char *chipName(uint8_t id) {
  switch (id) {
    case 0x68: return "MPU-6050 (정품 ID)";
    case 0x70: return "MPU-6500 계열 (호환칩)";
    case 0x71: return "MPU-9250 계열";
    case 0x72: case 0x98: case 0x19: return "MPU-6050 호환칩 (클론)";
    default:   return "알 수 없음 (그래도 데이터가 나오면 사용 가능)";
  }
}

bool initMpu() {
  for (uint8_t a : {0x68, 0x69}) {
    Wire.beginTransmission(a);
    if (Wire.endTransmission() == 0) { mpuAddr = a; break; }
  }
  if (!mpuAddr) return false;
  uint8_t id = 0;
  readRegs(REG_WHO_AM_I, &id, 1);
  Serial.printf("I2C 주소 0x%02X, WHO_AM_I = 0x%02X → %s\n", mpuAddr, id, chipName(id));
  if (id != 0x68) Serial.println("  ※ 0x68 이 아니면 Adafruit_MPU6050 라이브러리(03/06/07 스케치)는 인식 실패할 수 있음");

  writeReg(REG_PWR_MGMT_1, 0x80); delay(100);   // 리셋
  writeReg(REG_PWR_MGMT_1, 0x01);               // 깨우기 + 자이로 X 클럭
  writeReg(REG_CONFIG, 0x03);                   // 디지털 저역통과 44Hz (진동 잡음 감소)
  writeReg(REG_SMPLRT_DIV, 9);                  // 1kHz / (1+9) = 100Hz
  writeReg(REG_GYRO_CFG, 0x08);                 // ±500 dps
  writeReg(REG_ACCEL_CFG, 0x00);                // ±2 g (기울기 분해능 최대)
  delay(50);
  return true;
}

// 가만히 둔 상태에서 1초 평균 → 자이로 영점. 움직였으면 false
bool calibrateGyro() {
  double s[3] = {0, 0, 0}, s2 = 0;
  float save[3] = {gBias[0], gBias[1], gBias[2]};
  gBias[0] = gBias[1] = gBias[2] = 0;
  const int N = 100;
  for (int i = 0; i < N; i++) {
    Raw r;
    if (!readRaw(r)) { memcpy(gBias, save, sizeof(save)); return false; }
    s[0] += r.gx; s[1] += r.gy; s[2] += r.gz;
    s2 += r.gx * r.gx + r.gy * r.gy + r.gz * r.gz;
    delay(10);
  }
  double var = s2 / N - (s[0] * s[0] + s[1] * s[1] + s[2] * s[2]) / ((double)N * N);
  if (var > 4.0) { memcpy(gBias, save, sizeof(save)); return false; }   // (2 dps)^2 이상 흔들림
  for (int k = 0; k < 3; k++) gBias[k] = s[k] / N;
  Serial.printf("자이로 영점: %.2f, %.2f, %.2f dps\n", gBias[0], gBias[1], gBias[2]);
  return true;
}

// 뷰어에게 기준 자세(중력 방향)를 알려 줌:  R,x,y,z
void printRef() { Serial.printf("R,%.4f,%.4f,%.4f\n", ref[0], ref[1], ref[2]); }

// 지금 자세를 0° 기준으로 (30개 평균)
void setReference() {
  double a[3] = {0, 0, 0}; int n = 0;
  for (int i = 0; i < 30; i++) { Raw r; if (readRaw(r)) { a[0] += r.ax; a[1] += r.ay; a[2] += r.az; n++; } delay(10); }
  if (!n) return;
  for (int k = 0; k < 3; k++) { ref[k] = a[k] / n; lp[k] = ref[k]; }
  Serial.printf(">> 기준 저장: 중력 방향 (%.3f, %.3f, %.3f) g\n", ref[0], ref[1], ref[2]);
  if (viewer) printRef();
}

float wrap180(float a) { while (a > 180) a -= 360; while (a < -180) a += 360; return a; }

float angleBetween(const float *u, const float *v) {
  float dot = u[0] * v[0] + u[1] * v[1] + u[2] * v[2];
  float nu = sqrtf(u[0] * u[0] + u[1] * u[1] + u[2] * u[2]);
  float nv = sqrtf(v[0] * v[0] + v[1] * v[1] + v[2] * v[2]);
  if (nu == 0 || nv == 0) return 0;
  return acosf(constrain(dot / (nu * nv), -1.0f, 1.0f)) * RAD2DEG;
}

void noiseTest() {
  Serial.println("정지 잡음 측정 5초... 건드리지 마세요");
  double m = 0, m2 = 0, gm = 0; int n = 0;
  uint32_t t0 = millis();
  while (millis() - t0 < 5000) {
    Raw r;
    if (readRaw(r)) {
      float a[3] = {r.ax, r.ay, r.az};
      float t = angleBetween(a, ref);
      n++; double d = t - m; m += d / n; m2 += d * (t - m);
      gm += sqrtf(r.gx * r.gx + r.gy * r.gy + r.gz * r.gz);
    }
    delay(10);
  }
  double sd = n > 1 ? sqrt(m2 / (n - 1)) : 0;
  Serial.printf("기울기 평균 %.2f° | 표준편차 %.3f° | 자이로 평균 %.2f dps | %d샘플\n", m, sd, gm / n, n);
  Serial.printf("판정: %s (목표: 표준편차 < 0.3°, 자이로 < 1 dps)\n", (sd < 0.3 && gm / n < 1.0) ? "통과" : "확인 필요");
}

void help() {
  Serial.println("명령: z 기준 저장 | p 플로터/텍스트 | v PC 뷰어 스트림 | s 정지 잡음 측정 | c 자이로 영점 | h 도움말   (BOOT 버튼 = z)");
}

void setup() {
  Serial.begin(115200);
  delay(1500);
  pinMode(PIN_STATUS_LED, OUTPUT);
  digitalWrite(PIN_STATUS_LED, HIGH);
  pinMode(PIN_BOOT_BTN, INPUT_PULLUP);
  Wire.begin(PIN_SDA, PIN_SCL, 400000);

  Serial.println("\n=== 08 MPU-6050 기울기 테스트 ===");
  while (!initMpu()) {
    Serial.printf("MPU 를 찾을 수 없음 (SDA=GPIO%d, SCL=GPIO%d). 배선 확인 후 자동 재시도...\n", PIN_SDA, PIN_SCL);
    for (int i = 0; i < 4; i++) { digitalWrite(PIN_STATUS_LED, LOW); delay(100); digitalWrite(PIN_STATUS_LED, HIGH); delay(150); }
  }
  Serial.println("자이로 영점 잡는 중 (2초간 움직이지 마세요)...");
  delay(500);
  if (!calibrateGyro()) Serial.println("  움직임이 감지됨 → 나중에 c 로 다시 하세요");
  setReference();
  Raw r; readRaw(r);
  fusedRoll = atan2f(r.ay, r.az) * RAD2DEG;
  fusedPitch = atan2f(-r.ax, sqrtf(r.ay * r.ay + r.az * r.az)) * RAD2DEG;
  Serial.printf("온도 %.1f°C\n", r.tempC);
  help();
}

void loop() {
  static uint32_t lastRead = 0, lastPrint = 0, lastStill = 0, failCount = 0;
  static bool lastBtn = false;
  uint32_t now = millis();

  // ---- 명령 ----
  if (Serial.available()) {
    String line = Serial.readStringUntil('\n'); line.trim();
    char c = line.length() ? line[0] : 0;
    if (c == 'z') setReference();
    else if (c == 'p') plotter = !plotter;
    else if (c == 'v' || c == 'V') {                 // v: 켜기/끄기 전환(사람용), V: 항상 켜기(뷰어 페이지용)
      viewer = (c == 'V') ? true : !viewer;
      Serial.println(viewer ? "뷰어 스트림 ON" : "뷰어 스트림 OFF");
      if (viewer) printRef();
    }
    else if (c == 's') noiseTest();
    else if (c == 'c') Serial.println(calibrateGyro() ? "자이로 영점 완료" : "움직임 감지 → 가만히 두고 다시");
    else if (c == 'h') help();
  }
  bool b = digitalRead(PIN_BOOT_BTN) == LOW;
  if (b && !lastBtn) setReference();
  lastBtn = b;

  if (now - lastRead < 10) return;          // 100Hz
  float dt = min(0.05f, (now - lastRead) / 1000.0f);   // 첫 루프/지연 시 튐 방지
  lastRead = now;

  Raw r;
  if (!readRaw(r)) {
    if (++failCount % 100 == 1) Serial.println("I2C 읽기 실패 → 배선/전원 확인");
    return;
  }

  // 1) 가속도만으로 구한 각도 (정확하지만 흔들림에 민감)
  float accRoll  = atan2f(r.ay, r.az) * RAD2DEG;
  float accPitch = atan2f(-r.ax, sqrtf(r.ay * r.ay + r.az * r.az)) * RAD2DEG;

  // 2) 상보필터: 자이로 적분(빠르고 부드러움) + 가속도(장기적으로 정확)
  fusedRoll  = wrap180(fusedRoll + r.gx * dt);
  fusedRoll  = wrap180(fusedRoll + (1 - COMP_K) * wrap180(accRoll - fusedRoll));
  fusedPitch = fusedPitch + r.gy * dt;
  fusedPitch = fusedPitch + (1 - COMP_K) * (accPitch - fusedPitch);

  // 3) 기준 자세 대비 기울기 (장착 방향과 무관, 0~180°)
  const float k = 0.15f;
  lp[0] += k * (r.ax - lp[0]); lp[1] += k * (r.ay - lp[1]); lp[2] += k * (r.az - lp[2]);
  float tilt = angleBetween(lp, ref);

  float gyroMag = sqrtf(r.gx * r.gx + r.gy * r.gy + r.gz * r.gz);
  float accMag = sqrtf(r.ax * r.ax + r.ay * r.ay + r.az * r.az);
  // 기준은 1g 가 아니라 이 모듈이 가만히 있을 때 측정한 가속도 크기(저가 모듈은 1.05~1.07g 로 읽힘)
  float refMag = sqrtf(ref[0] * ref[0] + ref[1] * ref[1] + ref[2] * ref[2]);
  if (gyroMag > STILL_DPS || fabsf(accMag - refMag) > 0.05f) lastStill = now;
  bool still = now - lastStill > 400;

  // 4) 자세 판정 (유지 시간 + 10° 히스테리시스)
  if (tilt > DRINK_DEG) { if (!drinkStart) drinkStart = now; } else if (tilt < DRINK_DEG - 10) drinkStart = 0;
  if (tilt > POUR_DEG)  { if (!pourStart)  pourStart  = now; } else if (tilt < POUR_DEG - 10)  pourStart  = 0;
  bool pour  = pourStart  && now - pourStart  >= POUR_HOLD;
  bool drink = drinkStart && now - drinkStart >= DRINK_HOLD;

  const char *pose;
  if (pour) pose = "거꾸로 (붓는 자세)";
  else if (drink) pose = "마시는 자세";
  else if (tilt < LEVEL_DEG) pose = still ? "수평 · 정지" : "수평 · 흔들림";
  else pose = still ? "기울어짐 · 정지" : "기울어짐 · 움직이는 중";

  // 보드 LED: 수평+정지면 켜짐, 마시는 자세면 깜빡임
  if (drink || pour) digitalWrite(PIN_STATUS_LED, (now / 150) % 2 ? LOW : HIGH);
  else digitalWrite(PIN_STATUS_LED, (tilt < LEVEL_DEG && still) ? LOW : HIGH);

  // ---- 출력 ----
  if (viewer) {
    // PC 뷰어용: 50Hz.  V,ms,roll,pitch,tilt,gx,gy,gz,ax,ay,az,lpx,lpy,lpz,flags
    // flags 비트: 1=정지, 2=수평, 4=마시는 자세, 8=붓는 자세
    if (now - lastPrint >= 20) {
      lastPrint = now;
      int flags = (still ? 1 : 0) | (tilt < LEVEL_DEG ? 2 : 0) | (drink ? 4 : 0) | (pour ? 8 : 0);
      Serial.printf("V,%lu,%.1f,%.1f,%.1f,%.2f,%.2f,%.2f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%d\n",
                    (unsigned long)now, fusedRoll, fusedPitch, tilt, r.gx, r.gy, r.gz,
                    r.ax, r.ay, r.az, lp[0], lp[1], lp[2], flags);
    }
  } else if (plotter) {
    // 시리얼 플로터: 가속도만 쓴 roll 과 필터 roll 을 비교해 보세요 (흔들 때 차이가 큼)
    Serial.printf("accRoll:%.1f roll:%.1f pitch:%.1f tilt:%.1f drink:%d\n",
                  accRoll, fusedRoll, fusedPitch, tilt, drink ? 45 : 0);
  } else if (now - lastPrint >= 200) {
    lastPrint = now;
    Serial.printf("roll %+7.1f°  pitch %+6.1f°  | 기준 대비 %6.1f°  | 자이로 %6.1f dps | %s\n",
                  fusedRoll, fusedPitch, tilt, gyroMag, pose);
  }
}
