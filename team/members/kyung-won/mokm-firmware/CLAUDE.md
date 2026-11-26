# CLAUDE.md — 목말람(Mok-m-alarm) 펌웨어 작업 인수인계

이 파일은 Claude Code 가 세션을 시작할 때 자동으로 읽는 프로젝트 안내서입니다.
이전 작업은 Claude(Cowork, 클라우드 세션)에서 했고, 보드에 직접 접근할 수 없어서 **코드는 Claude 가, 업로드·시리얼 확인은 사용자가** 하는 방식이었습니다.
2026-11-25 부터는 Claude Code 가 Mac 에서 `arduino-cli` 와 `tools/serial_io.py` 로 직접 컴파일·업로드·시리얼 확인을 합니다.
자세한 경과는 `docs/HISTORY.md`, 테스트 기록은 `docs/test-log.md`, 측정 원자료는 `docs/data/` 참고.
마지막 갱신: 2026-11-26 (로드셀 보정·반복성, 09 실기 시험, 링 효과·단계식 스누즈, 버튼 디바운스)

## 1. 프로젝트

- 성균관대 공학설계 44팀 (경원 = 사용자, 민주, Poul, 동훈). 과제 채점표: `docs/채점기준표_한국어번역.pdf`
- **물병 받침대(스탠드)형** 스마트 음수 알림기. 텀블러를 받침대에 올려 두면 무게 변화로 "마신 양 / 마지막으로 마신 뒤 경과 시간"을 계산하고, 오래 안 마시면 LED 링으로 알림.
  - 처음엔 병에 끼우는 부착형이었으나 스탠드형으로 바뀜 → 들어 올리면 무게가 음수가 아니라 0g 근처가 됨, IMU 는 받침대 안에 있어 "마시는 자세" 판정은 못 쓰고 **더블탭 스누즈**에만 사용.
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
- 시리얼 출력은 `이름:값 이름:값` 형식. 이벤트는 `EVT,ms,이름,g,baseline,today` CSV (09 에서 `r` 실시간 출력 중일 땐 `# EVT 이름 값` 형태, SNOOZE 는 `# EVT SNOOZE 60분`). 스누즈 입력원은 `# 스누즈 입력: 버튼/더블탭`.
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
- 스탠드 모드 설정: `liftThresholdG = +30`, `liftHystG = 10`, `drinkMinG = 8`, IMU 자세 미사용(nullptr), 빈 받침대 5초 안정 & |값| ≤ 6g 이면 자동 0점.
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
sketches/09_final_firmware       rev Z 통합 펌웨어 (OLED 선택, 단계식 스누즈, 링 효과)
sketches/10_wiring_diagnostic    핀 진단 (HX711/I2C 핀 자동 탐색)
tools/ac.sh               arduino-cli 래퍼
tools/serial_io.py        비대화형 시리얼 송수신 (열 때마다 보드 재부팅됨)
tools/sync_common.sh      common → 스케치 복사
tools/viewers/            loadcell_viewer.html, 08_tilt_viewer.html
tools/live_plot/          실시간 그래프 서버 (live_plot.py + index.html)
```
