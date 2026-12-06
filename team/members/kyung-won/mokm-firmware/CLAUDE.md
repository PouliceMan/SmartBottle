# CLAUDE.md — 목말람(Mok-m-alarm) 펌웨어 작업 인수인계

이 파일은 Claude Code 가 세션을 시작할 때 자동으로 읽는 프로젝트 안내서입니다.
이전 작업은 Claude(Cowork, 클라우드 세션)에서 했고, 보드에 직접 접근할 수 없어서 **코드는 Claude 가, 업로드·시리얼 확인은 사용자가** 하는 방식이었습니다.
2026-11-25 부터는 Claude Code 가 Mac 에서 `arduino-cli` 와 `tools/serial_io.py` 로 직접 컴파일·업로드·시리얼 확인을 합니다.
자세한 경과는 `docs/HISTORY.md`, 테스트 기록은 `docs/test-log.md`, 측정 원자료는 `docs/data/` 참고.
마지막 갱신: 2026-12-06 (**모바일 앱 `../mokm-app` + BLE 연동 추가 — 12절**, 09 를 BLE 포함 빌드로 다시 업로드). 그 전: 11-30 (더블탭 스누즈 제거, **부착형 구조로 전환 결정**, MPU 역할 확정 — 아래 1·5·6·9절, 11절). 그 전: 11-26 로드셀 보정·반복성, 09 실기 시험, 링 효과·단계식 스누즈, 버튼 디바운스

## 1. 프로젝트

- 성균관대 공학설계 44팀 (경원 = 사용자, 민주, Poul, 동훈). 과제 채점표: `docs/채점기준표_한국어번역.pdf`
- **물병 부착형** 스마트 음수 알림기 (**11-30 확정**). 측정기를 물병 밑에 붙여서, 물병을 들면 측정기 전체가 같이 들림. 로드셀은 물병과 측정기 아래판 사이에 있고, 물병은 떼었다 붙일 수 있음. 무게 변화로 "마신 양 / 마지막으로 마신 뒤 경과 시간"을 계산하고, 오래 안 마시면 LED 링으로 알림.
  - 경과: 처음 부착형 → 11-26 까지 스탠드형으로 시험(09 스탠드 시나리오 17/17) → **11-30 다시 부착형**. 09 펌웨어는 아직 스탠드 설정(`liftThresholdG = +30`)이라 부착형 설정으로 바꿔야 함 (11절).
  - 스누즈는 **버튼으로만** (11-30 더블탭 제거). MPU-6050 은 판정 보조·기울기 보정·절전 깨우기에 씀 (11절).
  - **2026-11-26: OLED 는 쓰지 않기로 함.** 09 는 부팅 때 OLED(0x3C)가 응답하지 않으면 화면 없이 동작 (코드는 남겨 둠).
- 부품: ESP32-C3 SuperMini, **5kg 바(bar)형 로드셀** + HX711(10SPS), WS2812B 24-LED 링(하늘색→빨강), MPU-6050(GY-521), 12mm 택트 버튼(Tare), TP4056 + 1000mAh LiPo(라벨 "3.7V 1000mAh 3.7Wh XU100690-16004"). (0.96" SSD1306 OLED 는 미사용)

## 2. 사용자와 일하는 방식

- **한국어로 답할 것.** 단, 사용자가 채팅에서 "한 줄마다 아래에 영어 번역"을 요청한 적이 있음(2026-11-25) → 채팅 답변은 한 줄마다 한국어 + 바로 아래 영어 줄. 문서·주석·시리얼 메시지는 한국어만.
- 사용자는 "차근차근 하나씩" 진행하길 원함. 한 번에 한 단계씩, 무엇을 하고 무엇을 확인하면 되는지 명확하게.
- 하드웨어(배선, 판 누르기, 무게 올리기)는 사용자만 할 수 있음. 그 동작이 필요하면 **무엇을 언제 해야 하는지 말하고 기다릴 것.** 사용자가 말보다 먼저 움직이는 경우가 많으니 기록은 넉넉히 받고 구간을 값으로 찾을 것.
- 측정값을 해석할 땐 숫자 근거를 들어 판단하고, 모르는 건 모른다고 할 것. 확인 안 된 것을 "정상"이라고 하지 말 것. (예: 상판 없이 잰 값으로 "마운트 정상"이라 했다가 취소한 적 있음)
- 설계를 바꿀 땐 먼저 사용 시나리오와 대안을 표로 비교하고 추천안을 제시한 뒤 진행 (사용자가 이 방식을 원함. 포스터 "설계 과정 및 대안" 근거로도 씀).
- GitHub: 팀 저장소 `PouliceMan/SmartBottle` 의 `team/members/kyung-won/` 이 경원 폴더. 이 프로젝트는 그 안의 `mokm-firmware/` (11-26 부터). 팀 규칙(저장소 루트 `CLAUDE.md`): 자기 폴더에만 쓰기, `team/shared/` 는 PR 로만. 커밋/푸시는 사용자가 요청할 때만.

## 3. ★ 현재 하드웨어의 실제 배선 (rev Z)

| 기능 | GPIO | 상태 |
|---|---|---|
| HX711 DT / SCK | **7 / 10** | ✅ 확인 |
| 로드셀 → HX711 | 빨 E+ / 검 E− / 흰 A− / 초 A+ | ✅ 상판 가운데를 누르면 raw 증가 (선 바꿀 필요 없음) |
| I2C SDA / SCL (MPU-6050 0x68, OLED 0x3C 미사용) | **4 / 5** | ✅ MPU 응답 |
| MPU-6050 INT | 0 | 미확인 (평소 신호 없음) |
| 배터리 전압 ADC (30k/30k 분배, ×2) | 1 | ⚠ USB 만 연결했는데 5.1~5.8 V 로 읽힘 — 배터리 연결 후 재확인 |
| Tare 버튼 (12mm 택트, GPIO3 ↔ GND 대각선 다리, INPUT_PULLUP) | 3 | ✅ 11-26 연결. 접점 튐 있음 → 09 에 디바운스 넣음 |
| WS2812B DIN (링 5V → 보드 5V 핀, GND 공통) | 6 | ✅ 11-26 연결, 색 정상 |
| VIN_DET (USB 5V 감지, 11k/20k) | 20 | ⚠ USB 전원인데 LOW — 배선/분압 확인 필요. 지금은 충전 표시가 안 나올 뿐 |
| 보드 LED (active LOW) | 8 | 정상 |

배선도 그림: `docs/images/wiring_map.png`. 핀 정의 원본: `sketches/09_final_firmware/pins_revz.h`.

### ⚠ 로드셀 선 접촉 불안정 (11-26 여러 번 발생)

- 조립하거나 버튼·링을 연결하며 손댈 때 raw 가 **약 −4,500 으로 고정**되는 일이 10번 넘게 있었음 (로드셀 신호 없음. 로드셀을 아예 뺐을 때는 약 1,850).
- 이때 펌웨어는 받침대가 비었다고 보고, 버튼을 누르면 **엉뚱한 영점**이 잡힘(−4,221 등). 저장(`s`)만 안 하면 `l` 이나 재부팅으로 NVS 값(offset 495817)이 돌아옴.
- **시험 전에 빈 받침대 raw 가 약 495,800 근처인지 먼저 확인할 것.** 납땜·커넥터 고정 필요.

### ⚠ 핀 불일치 함정 (실제로 한 번 겪음)

- `common/pins.h` 와 **00~08 스케치는 옛 배선**(HX711 DT=3/SCK=4, I2C SDA=6/SCL=7, MPU INT=1, LED DIN=10, BAT ADC=0)을 씀.
- 현재 하드웨어에서 01 을 올리면 `raw:0` 만 나옴 (2026-11-25 실제 증상). 센서 고장이 아님.
- **현재 배선에서 그대로 쓸 수 있는 스케치: `01b_loadcell_rawcheck`, `09_final_firmware`, `10_wiring_diagnostic`.**
- 00~08 을 다시 쓰려면 먼저 `common/pins.h` 를 rev Z 로 바꾸고 `tools/sync_common.sh` 실행. (아직 안 함 — 사용자와 상의 후 진행. 옛 `PIN_LED_PWR_EN 20` 은 rev Z 의 VIN_DET 와 충돌하므로 제거해야 함)

## 4. 진행 상황

| 단계 | 스케치 | 상태 |
|---|---|---|
| 00 | i2c_scanner | 통과 (옛 배선 시절) |
| 01 | loadcell_calibration | 통과 (옛 배선 시절, 1g = 394.8 counts) |
| 02 | weight_filter | 통과 (보고) |
| 03 | mpu6050_motion | 통과 |
| 04 | oled_display | 통과 (OLED 는 이제 미사용) |
| 05 | led_ring | 통과 (보고) |
| 06 | drink_detection | 옛 배선용. rev Z 에서는 09 로 시험 |
| 07 | power_test | 통과 (보고, 전류 수치/배터리 수명 계산은 미기록) |
| 08 | tilt_test | 통과 |
| 01b | loadcell_rawcheck (rev Z 핀) | **통과 (11-26)**: 보정 `t` → `c 304` → `n` → `s`. offset **495817**, **404.045 counts/g**, 잡음 표준편차 0.127 g. 284 g 7회 283.3~285.4 g (±1.4 g) |
| 09 | final_firmware (rev Z) | **실기 통과 (11-26)**: 부팅·보정 불러오기·IMU·링·버튼 OK. 스탠드 시나리오 17/17 (들었다 놓기 7/7, 한 모금 3/3, 누르기 4/4, 리필 3/3). 알림·스누즈·합계 초기화 OK |
| 10 | wiring_diagnostic | 실행 완료 (11-25). 결과는 위 3절 |

- 마운트: 11-25~26 재조립 후 감도 404 counts/g (이론 약 430), 0~907 g 10점 직선 맞춤 R² = 0.9999996. 예전 마운트 문제(92.5 counts/g, 0점 이동 −36 g)는 해결된 상태. 조립 직후 1~2분 크리프(약 −7 g) 후 안정, 빈 받침대 0점은 몇 분에 약 +1.5 g 서서히 이동 → 09 자동 0점이 흡수.

## 5. 열린 문제

1. **로드셀 선 접촉 불안정** (위 3절). 납땜 또는 커넥터 고정 필요. 고정 전까지는 시험마다 raw 먼저 확인.
2. VIN_DET(GPIO20) LOW, 배터리 ADC(GPIO1) 이상값. 배터리 연결 후 재확인. VIN_DET 를 고치면 **USB 충전 표시가 스누즈·알림 표시보다 우선**하므로 우선순위 재검토 필요.
3. 전원 스위치 없음. 배터리(+)와 보드 5V 핀 사이 슬라이드 스위치 권장 (USB 역류 방지도 겸함). 소프트웨어 deep sleep 만으로는 WS2812B 대기 전류 때문에 "끄기"가 안 됨.
4. 스탠드 시나리오 각 10회(README 권장)는 아직 못 채움 (3~7회).
5. 버튼이 상판에 힘을 줘서 `PRESS 163g` 이 찍힘 (판정은 맞게 무시). 버튼 위치를 상판과 분리하면 더 깔끔.
6. 8 g 미만으로 홀짝 마시면 그 자리에서 DRANK 가 안 잡히고 다음 마심에 합쳐짐 (drinkMinG = 8).

## 6. 다음 할 일 (우선순위)

**11-30 부터는 11절의 부착형 작업 순서가 최우선.** 아래는 그와 함께 할 하드웨어 일.

1. 로드셀 선 납땜/고정 → 받침대를 흔들어도 raw 가 −4,500 으로 안 떨어지는지 확인.
2. 배터리 연결 후 09 에서 배터리 전압(`b <V>` 보정)·VIN_DET 확인, 충전 표시 우선순위 결정.
3. 스탠드 시나리오 각 10회로 성공률 채우기 (`docs/data/` 에 CSV 로 남기기).
4. 케이스까지 조립한 완성품으로 배터리 구동 최종 시연.
5. 선택: 슬라이드 스위치, `common/pins.h` rev Z 이전, 07 전류 → 배터리 수명 계산, 09 저전력(light sleep), BLE/앱 전송(09 `pollEvents` 의 TODO), TP4056 R_PROG 2.4kΩ(≈500mA).

## 7. 빌드 · 업로드 · 시리얼 (Mac)

```bash
# 설치 상태 (11-26 확인): arduino-cli 1.6.0, esp32:esp32 3.3.12, Adafruit 라이브러리 전부, pyserial 3.5
tools/ac.sh check-all                         # 전 스케치 컴파일 확인 (11-26: 12개 모두 OK)
tools/ac.sh both 09_final_firmware            # 컴파일 + 업로드 (포트 자동: /dev/cu.usbmodem*)
python3 tools/serial_io.py -t 8               # 8초 출력 수집
python3 tools/serial_io.py -t 10 -c p -c l    # 명령 보내고 수집
```

- FQBN: `esp32:esp32:nologo_esp32c3_super_mini:CDCOnBoot=cdc` (**11-25 확인됨**, 메뉴 키 `cdc` 존재).
- 포트 이름은 꽂는 위치마다 바뀜 (`usbmodem1201`, `1101`, `101` 모두 나왔음). `ac.sh`·`serial_io.py` 는 자동으로 찾음.
- **`serial_io.py` 로 포트를 열 때마다 보드가 재부팅됨** (rst:0x15 USB_UART_CHIP_RESET). 상태가 이어져야 하는 시험(시나리오 등)은 포트를 한 번만 열고 계속 기록할 것 (아래 실시간 그래프 서버 사용).
- IDE 에서 쓰던 설정: **USB CDC On Boot = Enabled**(꺼져 있으면 시리얼이 비어 보임), **Erase All Flash Before Sketch Upload = Disabled**(켜면 NVS 보정값이 지워짐).
- 업로드 실패 "No serial data received" 또는 포트 사용 중: 시리얼 모니터/그래프 서버를 닫고 재시도 (`lsof /dev/cu.usbmodem*`). 안 되면 BOOT 누른 채 USB 꽂기. 배터리는 빼고 USB 만으로.
- 라이브러리 다운로드가 프록시 에러로 실패하면 `~/.arduinoIDE/arduino-cli.yaml` 의 `network: proxy: http://_/` 두 줄 삭제(과거 실제 원인).
- `arduino-cli monitor` 는 대화형이라 Claude Code 에서 끝나지 않으니 쓰지 말 것.
- 그래프
  - `tools/viewers/loadcell_viewer.html`: Chrome/Edge 에서 파일로 직접 열기 (Web Serial).
  - 실시간 그래프 서버(11-25 작성): `python3 tools/live_plot/live_plot.py` → http://localhost:8765. 포트 자동 탐색, raw 그래프 + 측정 지점 기록 + 직선 보정, `/log` 로 명령 응답·EVT 줄 읽기, `POST /cmd?c=...` 로 보드에 명령 전송. **실행 중에는 포트를 잡고 있으므로 업로드 전에 끌 것.** 09 는 부팅 후 `r` 을 보내야 raw 를 출력함.

## 8. 코드 구조와 규칙

- `common/` 이 공용 헤더 원본. 수정하면 `tools/sync_common.sh` 로 각 스케치 폴더에 복사 (Arduino 는 스케치 폴더 안 파일만 컴파일). `pins_revz.h` 는 09 전용이라 복사 대상 아님. 01b 는 핀을 `.ino` 안에 직접 정의.
- `Hx711Lite.h`: 라이브러리 없는 HX711 드라이버(채널 A, 게인 128, 읽는 동안 인터럽트 차단 — SCK 60µs 이상 HIGH 면 power-down). `ScaleCal`(offset, countsPerGram, emptyBottleG)을 NVS 네임스페이스 `"mokm"` 에 저장. 01/01b/06/09 가 같은 보정값을 공유. **현재 저장값: offset 495817, cpg 404.045** (11-26).
- 시리얼 출력은 `이름:값 이름:값` 형식. 이벤트는 `EVT,ms,이름,g,baseline,today` CSV (09 에서 `r` 실시간 출력 중일 땐 `# EVT 이름 값` 형태, SNOOZE 는 `# EVT SNOOZE 60분`). 스누즈 입력원은 `# 스누즈 입력: 버튼` (더블탭은 11-30 제거).
- 01 계열 명령: `t` 영점, `c <g>` 보정, `n` 잡음 테스트(저장 아님!), `r` 실시간 on/off, `s` 저장, `l` 불러오기, `h` 도움말. 01b 추가: `z` delta 기준 리셋, `m` 최소/최대/변동폭.
- 09 명령: `t c s l r n` + `m <분>` 알림 간격(저장됨, 기본 60 — 시험 후 되돌릴 것), `d <g>` 마심 최소량, `w <ms>` 안정 시간, `z` 자동 0점, `e` 빈 텀블러 무게 저장, `x` 오늘 합계 초기화, `L` IMU 기준, `b <V>` 배터리 보정, `o <초>` OLED 켜짐 시간, `g <ml>` 하루 목표, `p` 상태, **`v <1~5>` 링 효과 미리보기**(1 영점, 2 스누즈 1→2→3, 3 합계 초기화, 4 저장, 5 실패), `h`.
- 09 버튼(GPIO3): 짧게 = 빈 받침대면 영점, 텀블러 있으면 스누즈 / 3초 = 오늘 합계 초기화. 디바운스: 40 ms 안정 + 뗀 뒤 250 ms 무시.
- 09 링 효과 (11-26 사용자와 정함): 영점 = 흰색 두 번 빠르게, 보정·저장 = 흰색 한 번, 스누즈 = 민트(0,60,28) 단계 수만큼 깜빡임 + 스누즈 중 6초 주기 민트 숨쉬기, 합계 초기화 = 금색이 한 바퀴 차오름, 실패 = 빨강. 평소 경과 색(옅은 파랑 → 주황 → 빨강)·마심 파란 물결과 겹치지 않게 고른 색.
- 주석과 시리얼 메시지는 한국어.
- GPIO20 은 기본 풀업이 있어 VIN_DET 는 `pinMode(INPUT)`. GPIO9(BOOT), 18/19(USB) 는 건드리지 말 것.
- `Adafruit_SSD1306::begin()` 은 화면이 없어도 true → 09 는 I2C 주소 응답을 먼저 확인.

## 9. 판정 알고리즘 요약 (DrinkDetector / WeightFilter)

- WeightFilter: 중앙값(5) → EMA(alpha 0.35, 20g 이상 계단 변화는 즉시 반영) → 안정 판정(±2g 가 stableMs 유지; 09 는 3000ms) → stableValue(최근 10개 평균). 시리얼 `stable` 은 플로터 눈금 때문에 0/20 으로 출력.
- DrinkDetector 상태: INIT, ON_DESK, DISTURBED, LIFTED, SETTLING. 내려놓고 안정되면 baseline 대비 변화로 판정: ≤ −drinkMinG → DRANK(300g 이상 또는 뒤집힘+150g → POURED), ≥ +refillMinG(20) → REFILL, 그 외 NO_CHANGE. PRESS(>150g), 느린 드리프트 추적(±3g), EMPTY, REMIND, SNOOZE.
- 스탠드 모드 설정 (현재 09, 부착형으로 바꿀 예정 → 11절): `liftThresholdG = +30`, `liftHystG = 10`, `drinkMinG = 8`, IMU 자세 미사용(nullptr), 빈 받침대 5초 안정 & |값| ≤ 6g 이면 자동 0점.
- **스누즈 (11-26 변경)**: `snoozeMore()` — 스누즈가 아닐 때 누르면 지금부터 30분, 스누즈 중 또 누르면 처음 누른 때부터 30분씩 더, 최대 3단계(90분), 최대에서 또 누르면 유지. 끝나는 조건은 시간 만료 또는 DRANK 뿐 (직접 끄기 없음 — 사용자 결정). 근거: 식사 30~60분, 수업·회의 50~90분. 기존 `snooze()`(10분 고정)는 06 용으로 남김.
- 알림 피로 방지: 알림이 5분 넘게 이어지면 링이 조용한 알림(1분에 몇 번만 숨쉬기)으로 바뀜 (`HydrationLed::calmAfterMs`).
- 들고 내려놓을 때 ±20~30g 순간값은 실제 힘(손, 충격)이므로 무시하고 **안정된 값만** 비교하는 구조.

## 10. 파일 지도

```
CLAUDE.md                 ← 이 파일
README.md                 부품별 테스트 스케치 설명(옛 배선 기준 표 포함) + 09 절
docs/HISTORY.md           11-25 까지의 경과, 측정값, 오류와 해결, 설계 판단 (이후는 test-log.md)
docs/test-log.md          사용자가 GitHub 에 올리는 테스트 기록 (11-26 갱신: 10, 01b, 09)
docs/data/                측정 원자료 CSV (11-25 보정 10점, 11-26 284 g 반복성, 09 시나리오)
docs/images/              wiring_map (현재 배선), loadcell_mount_section (마운트 단면)
docs/채점기준표_한국어번역.pdf
common/                   공용 헤더 원본 (pins.h 는 옛 배선!)
sketches/00~08            부품별 테스트 (옛 배선)
sketches/01b_loadcell_rawcheck   rev Z 핀으로 raw 확인 + 보정
sketches/09_final_firmware       rev Z 통합 펌웨어 (OLED 선택, 단계식 스누즈, 링 효과, BleLink.h = BLE)
../mokm-app/              모바일 앱(Expo) — 12절
sketches/10_wiring_diagnostic    핀 진단 (HX711/I2C 핀 자동 탐색)
tools/ac.sh               arduino-cli 래퍼
tools/serial_io.py        비대화형 시리얼 송수신 (열 때마다 보드 재부팅됨)
tools/sync_common.sh      common → 스케치 복사
tools/viewers/            loadcell_viewer.html, 08_tilt_viewer.html
tools/live_plot/          실시간 그래프 서버 (live_plot.py + index.html)
```

## 11. 2026-11-30 결정: 부착형 전환과 MPU-6050 역할

### 판정 방식
- **마셨는지는 무게로만 판정.** 기울기로 "마심/버림"을 판단하지 않음 (빨대로 마시거나, 책상에 둔 채 마시는 경우를 설명 못 함 — 사용자 결정).
- 규칙: 가만히 있을 때의 무게를 움직이기 전 무게와 비교. 줄면 DRANK, 늘면 REFILL, 그대로면 NO_CHANGE, 한 번에 300 g 넘게 줄면 POURED.
- 빨대로 책상에서 마시는 경우는 DISTURBED 경로(흔들림 → 다시 안정 → 비교)로 잡음.

### 부착형 설정 (측정 후 확정)
- 들면 로드셀 값이 음수로 감 → `liftThresholdG` 약 −30 g 예상 (측정으로 확정).
- 영점은 **물병을 뗀 측정기만 책상에 둔 상태**에서 잡음. 자동 0점 조건(지금은 "빈 받침대 5초 안정 & |값| ≤ 6 g")을 부착형에 맞게 다시 짜야 함.

### MPU-6050 역할
| 역할 | 결정 |
|---|---|
| 움직이는 동안 판정 보류, 가만히 있을 때만 판정 | 넣음 |
| 기울기 보정: 무게 ÷ cos θ (평평한 곳에서 `L` 로 수평 기준 한 번 저장) | 넣음 |
| 10° 넘게 기울면 판정 보류 | 넣음 |
| 뒤집어 두면 알림 쉬기: 물병을 뗀 측정기(무게 ≈ 0)를 몇 초 엎어 두면 일시정지, 바로 세우면 재개, 링으로 표시 | 넣음 |
| 건드리면 깨우기: 가만히 있으면 light sleep, 들면 INT(GPIO0)로 깨어남 + 알림용 타이머 깨우기, 전류 측정 | 넣음 |
| 사용 패턴 기록 (하루에 몇 번 들었는지 등) | 고려사항으로만 둠 |
| 영점 보호 (기울면 영점 금지) | 뺌 — 기울기 보정이 있으면 기울어진 책상에서 영점을 잡아도 됨 |
| 넘어짐 감지, 들면 진행 상황 표시, 온도 기록 | 이번에는 안 함 |

### 기울기 관련 사실
- 기울어도 측정은 됨. 읽힘 = 실제 무게 × cos θ. 500 g 기준 오차: 1° 0.08 g, 2° 0.30 g, 5° 1.9 g, 10° 7.6 g.
- 마신 양은 같은 기울기에서 잰 두 값의 차이라 영향이 거의 상쇄됨. sin θ 방향 옆힘(로드셀 crosstalk)은 완전히 보정 못 함.
- 예전 시험에서 IMU 모듈 자체가 수평에서 약 7.6° 틀어져 붙어 있었음 → `L` 로 기준 저장이 필요한 이유.

### 작업 순서
1. 측정: 들었을 때 무게, 기울기, 안정까지 걸리는 시간, 물병 뗀 무게, 뒤집었을 때 IMU 값.
2. 부착형 설정 + 움직임 판정 보류 + 기울기 보정 + 10° 보류 + 자동 0점 재설계.
3. 시나리오 시험 (빨대, 쐐기로 기울인 책상 포함).
4. 뒤집어 두면 알림 쉬기.
5. light sleep 깨우기 + 전류 측정.

### 현재 코드 상태 (11-30)
- 09: 더블탭 스누즈 제거. **측정용으로 IMU 폴링을 다시 넣어** `r` 출력 줄 끝에 `tilt:.. gyro:.. acc:.. still:.. drink:.. inv:..` 를 붙임. 판정은 아직 스탠드 설정 그대로(`det.update(..., nullptr)`). **12-06: BLE(`BleLink.h`) 포함 빌드(737,273 bytes)를 보드에 업로드함** (부착형 설정 변경은 아직 안 함).

## 12. 2026-12-06: 모바일 앱과 BLE 연동 (앱 코드는 `../mokm-app/`)

### 앱
- Expo SDK 58 / React Native + 웹, TypeScript. 화면 글씨는 **영어**, 글꼴 IBM Plex Sans KR, 코드 주석은 한국어. 실행: `cd ..\mokm-app` → `npx.cmd expo start --web` (Windows 에서는 `npx` 대신 `npx.cmd`, bash 에서는 node PATH 가 깨져 PowerShell 사용). Expo 로그인이 필요했음(경원 계정으로 해 둠).
- 기능: 마지막으로 마신 뒤 경과(큰 글씨), 물방울 속 오늘 마신 양, 레포트(시간대별), 하루 목표·알림 시간 설정 화면(홈의 "Set Today's Goal"), 알림 전체 화면, 스누즈(1회 30분 → 2회 60분 → 3회 90분, 처음 누른 때부터 누적, 시간이 되면 자동 해제), 첫 실행 튜토리얼 + "How to use" 버튼.
- 물병이 없을 땐 시뮬레이터(1분에 한 모금). 연결 버튼은 **Web Bluetooth** 를 씀 → https 또는 `localhost` 에서만, Chrome/Edge 와 iPhone 의 **Bluefy** 에서만 됨 (iPhone Safari/Chrome 은 안 됨). Expo Go 는 BLE 네이티브 모듈을 못 써서 BLE 시험 불가.
- 저장 키(AsyncStorage): `mokm.events.v1`, `mokm.settings.v1`, `mokm.snooze.v1`, `mokm.tutorialSeen.v1`.
- 구조: `App.tsx`, `src/useHydration.ts`(이벤트·설정·스누즈·알림), `src/webBle.ts`(Web Bluetooth), `src/mockBottle.ts`(시뮬레이터), `src/WaterDrop.tsx`, `src/Tutorial.tsx` + `src/tutorialHtml.ts`(생성된 파일). `BottleLink` 인터페이스(`src/types.ts`)로 시뮬레이터와 실제 물병을 바꿔 끼움.

### BLE 규격 (`sketches/09_final_firmware/BleLink.h`)
- 기기 이름 **`mokm`**, 서비스 `96b20001-8bd5-4438-9a3d-ed0b961c7ccd`, 값은 모두 little-endian.
- `96b20002…` 오늘 마신 양 uint16 mL (읽기·알림), `96b20003…` 하루 목표 uint16 mL (읽기·쓰기, 250~6000, 앱에서 바꾸면 NVS `goalMl` 저장), `96b20010…` 마신 뒤 경과 uint32 초 (읽기·알림, **목말람 확장** — 시계 동기화 없이 "마지막으로 마신 물"을 구함).
- 전원이 켜져 있는 동안 계속 광고, 끊기면 다시 광고(배터리 절약용 창 열기 없음). 시리얼에 `# BLE …` 디버그 줄이 찍힘.
- 서비스 번호는 본팀 `firmware/ble_protocol.md` 와 같은 뿌리라서 **본팀 물병(`SmartBottle`)도 선택창에 같이 뜸**. 그걸 고르면 `NotFoundError: No Characteristics matching UUID 96b20010…`. 반드시 `mokm` 을 고를 것. (본팀 폴더는 건드리지 않음.)

### 시험 결과와 알려진 문제
- 확인됨: 웹 버전 화면, iPhone Bluefy 연결, 마신 양·경과 시간 표시. 8 g 미만으로 마시면 안 늘어남(`drinkMinG`). 보드는 내려놓고 약 3~6초 뒤에 판정해 전송.
- 한 번 "인식이 안 되거나 너무 늦음" 발생, 새로고침 후 정상. **원인은 못 찾음.**
- 연결 실패 예외가 화면에 안 보이던 것을 `webBle.ts` 에서 `console.error('[mokm BLE] 연결 실패: …')` 로 고침. 연결이 안 되면 F12 콘솔을 볼 것.
- 12-06 연결이 안 됐던 원인은 `smartbottle` 을 고른 것으로 보임(직접 확인하지는 않음). 09 를 다시 올린 뒤 `mokm` 으로 연결 성공.
- Windows 의 Bluetooth 장치 목록에는 웹 블루투스 연결이 안 보일 수 있음. 보드는 한 번에 한 기기만 연결되므로 폰과 노트북을 동시에 연결하지 말 것.
- Windows 에서 보드 포트는 COM5 였다가 COM6 으로 바뀜. 업로드: `arduino-cli upload -p COMn --fqbn esp32:esp32:nologo_esp32c3_super_mini:CDCOnBoot=cdc sketches\09_final_firmware`, 시리얼: `$env:PYTHONIOENCODING='utf-8'; python tools\serial_io.py -p COMn -t 6 -c p` (포트를 열 때마다 보드 재부팅).

### 공유(배포)
- 정적 빌드: `npx.cmd expo export --platform web` → `dist/`(깃 제외). Netlify Drop 은 이름에 `node_modules` 가 든 폴더를 올리지 않아 글꼴이 404 → 내보낸 뒤 `dist/assets/node_modules` 를 `dist/assets/vendor` 로 바꾸고 JS 안의 경로 `assets/node_modules/` 도 `assets/vendor/` 로 고쳐야 함 (12-06 로컬 `dist` 는 고쳐 둠, **다음 export 때 다시 해야 함**).
- Netlify 주소 `https://gregarious-buttercream-6ff648.netlify.app` 은 공개이지만 **예전 빌드가 올라가 빈 화면**. 고친 `dist` 를 Deploys 에 다시 끌어다 놓아야 함. 친구가 Cloudflare Pages 로 올려 주는 방법도 준비(`mokm-app/mokm-web.zip`, 깃 제외).
- 폰으로 시험하는 임시 공개 주소: `npx.cmd serve -s dist -l 8090` + `cloudflared tunnel --url http://localhost:8090`. 이 와이파이에서는 터널이 안 켜졌고(QUIC·TCP 7844 시간 초과) **폰 핫스팟에서 켜짐.** 주소는 켤 때마다 바뀜.

### 열린 문제 (앱)
1. 스누즈 종료 규칙 불일치: 앱은 시간으로만 끝남, 펌웨어는 마시면(DRANK) 끝남, 튜토리얼 8번 카드는 "마시면 바로 풀림". 하나로 맞출 것.
2. 앱의 스누즈·알림 시간이 보드에 전달되지 않음(앱 → 보드 쓰기 항목 없음). 스누즈 중 LED 를 조용히 하려면 필요.
3. 자동 재연결, 끊긴 동안 마신 기록 보존, 선택창에서 `mokm` 만 보이게 거르기(`namePrefix`), 배터리 절약용 광고 창.
4. Netlify 재업로드 및 팀원 공유. 앱 코드는 `kyung-won/app-ble` 브랜치.
