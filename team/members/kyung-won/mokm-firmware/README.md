# Mok-m-alarm 부품별 테스트 스케치

> **먼저 `CLAUDE.md` 를 읽으세요.** 아래 2절 배선표와 `common/pins.h`, 00~08 스케치는 **옛 배선** 기준입니다.
> 현재 하드웨어는 rev Z 배선(HX711 DT=7/SCK=10, I2C SDA=4/SCL=5)이며, 그대로 쓸 수 있는 스케치는 `01b_loadcell_rawcheck`, `09_final_firmware`, `10_wiring_diagnostic` 입니다.


ESP32-C3 SuperMini 기반 스마트 물병 받침대의 **빌드 순서(1 로드셀 → 2 필터 → 3 음수 감지 → 4 LED → 5 전력)** 에 맞춘 단계별 테스트 코드입니다.
모든 스케치는 ESP32 Arduino core 3.3 / `Nologo ESP32C3 Super Mini` 보드로 컴파일 확인했습니다. (실제 하드웨어 동작은 각자 확인 필요)

```
sketches/
  00_i2c_scanner           I2C 배선 확인 (OLED 0x3C, MPU 0x68)
  01_loadcell_calibration  영점·보정·잡음 측정 → NVS 저장
  02_weight_filter         중앙값+EMA 필터, 안정 판정(±2g/2초), 상태 분류
  03_mpu6050_motion        기울기, 정지, 마시는 자세, 붓기, 더블탭, INT 핀
  04_oled_display          물방울 UI (센서 없이 단독)
  05_led_ring              색 그라데이션, 알림 숨쉬기, 마심 애니메이션, 추정 전류
  06_drink_detection       ★ 핵심 알고리즘: 로드셀 + IMU → 마심/리필/버림/누름 판정 + 타이머
  07_power_test            모드별 전류 측정, light/deep sleep, MPU INT 깨우기
common/                    공용 모듈 원본 (각 스케치 폴더에 복사본이 들어 있음)
tools/sync_common.sh       common/ 수정 후 각 스케치로 다시 복사
```

공용 모듈은 나중에 통합 펌웨어를 만들 때 그대로 가져다 쓰도록 분리해 두었습니다.
`Hx711Lite.h`(HX711 드라이버) · `WeightFilter.h` · `MotionSense.h` · `DrinkDetector.h` · `WaterDropUI.h` · `HydrationLed.h`

## 1. Arduino IDE 설정

- 보드 매니저: **esp32 by Espressif Systems** (3.x)
- 보드: **Nologo ESP32C3 Super Mini** (없으면 `ESP32C3 Dev Module` + **Tools > USB CDC On Boot: Enabled**)
- 업로드가 안 되면: BOOT 누른 채 RESET 눌렀다 떼기 → BOOT 떼기 → 업로드
- 라이브러리 매니저에서 설치: **Adafruit MPU6050**, **Adafruit SSD1306**, **Adafruit GFX Library**, **Adafruit NeoPixel**
  (Adafruit Unified Sensor, BusIO 는 같이 설치됨)
- HX711 라이브러리는 **필요 없음** — `Hx711Lite.h` 를 직접 넣었습니다
  (라이브러리 매니저의 "HX711" 이 bogde / RobTillaart 두 종류라 API 가 달라 헷갈리는 문제 회피)

## 2. 배선 (pins.h)

| 부품 | 핀 | ESP32-C3 | 비고 |
|---|---|---|---|
| HX711 | VCC / GND | 3V3 / GND | 3.3V 로 줘야 DT 신호 레벨이 맞음 |
| HX711 | DT / SCK | **GPIO3 / GPIO4** | |
| 로드셀 → HX711 | 빨 / 검 / 흰 / 초 | E+ / E− / A− / A+ | 부호는 01 보정에서 자동 처리 |
| MPU-6050 | VCC / GND | 3V3 / GND | |
| MPU-6050 | SDA / SCL | **GPIO6 / GPIO7** | OLED 와 공유 |
| MPU-6050 | INT | **GPIO1** | deep sleep 깨우기 가능 핀(GPIO0~5) |
| OLED 0.96" | VCC / GND / SDA / SCL | 3V3 / GND / GPIO6 / GPIO7 | 주소 0x3C |
| WS2812B 링 | DIN | **GPIO10** (330Ω 직렬) | 링 전원에 470~1000µF 콘덴서 |
| WS2812B 링 | 5V / GND | 배터리(+) / GND | 아래 전원 주의 참고 |
| 배터리 전압(선택) | 100k/100k 분배 | GPIO0 | 100nF 병렬 |
| 링 전원 스위치(선택) | MOSFET 게이트 구동 | GPIO20 | 07 에서 사용 |

- **쓰지 않는 핀**: GPIO2·8·9 (부팅 모드를 정하는 스트래핑 핀). GPIO8 = 보드 파란 LED, GPIO9 = BOOT 버튼(테스트용 버튼으로 활용).
- GPIO21 은 부팅 로그가 나오므로 LED 데이터선으로 쓰지 않습니다.

### 전원 주의
- SuperMini 의 5V 핀은 USB VBUS 와 다이오드로만 분리되어 있는 것으로 알려져 있습니다. **배터리를 5V 핀에 직접 물린 채 USB 를 꽂으면 USB 5V 가 배터리 쪽으로 들어갈 수 있습니다.**
  → 배터리(+) 와 5V 핀 사이에 쇼트키 다이오드(1N5817 / SS14, 배터리→5V 방향) 또는 슬라이드 스위치를 두고, USB 업로드할 때는 배터리를 분리하세요.
- TP4056 모듈의 기본 충전 전류는 보통 1A(R_PROG 1.2kΩ) 입니다. 1000mAh 배터리 + 무선충전 5V/1A 모듈 조합이면 발열이 큽니다. R_PROG 를 2.4kΩ(≈500mA) 정도로 바꾸는 것을 권장합니다. 열은 로드셀 영점 드리프트의 원인이 됩니다.
- TP4056 모듈에 OUT+/OUT− 단자가 있으면(보호회로 포함형) 부하는 OUT 쪽에 연결하세요.

## 3. 테스트 순서와 통과 기준

| # | 스케치 | 통과 기준 |
|---|---|---|
| 00 | i2c_scanner | `0x3C OLED`, `0x68 MPU-6050` 모두 표시 |
| 01 | loadcell_calibration | `n` 잡음 테스트: 표준편차 < 0.5g, 최대−최소 < 2g. 100g/500g 추로 ±2g 이내. 들었을 때 **음수** |
| 02 | weight_filter | 책상 톡 쳐도 filt 거의 불변, 내려놓고 2초 내 STABLE |
| 03 | mpu6050_motion | `L` 저장 후 책상 위 tilt < 2°, 마시는 흉내 → DRINK=1, 더블탭 인식, 들 때 INT 출력 |
| 04 | oled_display | 1분(빠른 모드) 동안 물이 줄고 DRINK NOW! 깜빡, BOOT → 차오름 |
| 05 | led_ring | 파랑 → 주황(60분) → 빨강, BOOT → 파란 물결. 팔레트 3종 비교 |
| 06 | drink_detection | 아래 시나리오 표의 이벤트가 그대로 나오는지 |
| 07 | power_test | 모드 1~4 전류 기록 → 배터리 수명 계산 |

### 06 시험 시나리오 (각 10회 반복 → 성공률 기록 추천)

| 동작 | 기대 이벤트 |
|---|---|
| 들고 한 모금(20~30ml) 마시고 내려놓기 | `LIFT → (SIP_IMU) → PUTDOWN → DRANK 20~30` |
| 들었다가 마시지 않고 내려놓기 | `LIFT → PUTDOWN → NO_CHANGE` |
| 기울이기만 하고 내려놓기 | `SIP_IMU → … → NO_CHANGE → SIP_REVERTED` (타이머 원상복구) |
| 뚜껑을 세게 누르기 | `PRESS → NO_CHANGE` |
| 빨대로 마시기 (들지 않음) | `DRANK` (DISTURBED 경로) |
| 물 채워오기 | `REFILL` (들고 있을 때 마신 자세가 있었다면 타이머도 리셋) |
| 싱크대에 물 버리기 | `POURED` (합계에 안 들어감) |
| 거의 빈 상태 (`e` 로 빈 텀블러 무게 지정 후) | `EMPTY` / 채우면 `NOT_EMPTY` |
| 8시간 방치 | 이벤트 없음 (baseline 이 드리프트를 천천히 추적) |

시리얼에 나오는 `EVT,...` 줄을 복사해 스프레드시트에 붙이면 시험 기록표가 됩니다.

## 4. 주요 튜닝 값 (`DetectorConfig`, `WeightFilter`, `MotionSense`)

| 값 | 기본 | 의미 / 조정 방법 |
|---|---|---|
| `bandG`, `stableMs` | 2g, 2000ms | 안정 판정. 01 의 잡음 표준편차 × 4 정도가 bandG 의 하한 |
| `liftThresholdG` | −30g | 들었을 때 값(01 의 `r`로 확인)의 절반 정도로 |
| `drinkMinG` | 10g | 01 이 추천하는 값 이상. 한 모금 ≈ 20~30g |
| `smallSipG` | 4g | IMU 가 마시는 자세를 봤을 때의 최소 감소량 |
| `pressG` | 150g | 뚜껑 누름 판정 |
| `maxSipG`, `pourMinG` | 300g, 150g | 버림 판정 (한 번에 300g 이상 줄거나, 거꾸로 든 채 150g 이상) |
| `drinkDeg`, `drinkHoldMs` | 45°, 600ms | 03 플로터로 실제 마시는 각도 보고 조정 |
| `remindMs` | 60분 | 테스트할 땐 `m 1` |

브라우저 시뮬레이터에서 같은 로직으로 값을 바꿔 보고, `C++ 설정 내보내기`로 복사해 붙여 넣을 수 있습니다.

## 09 통합 펌웨어 (rev Z 배선도 기준)

`sketches/09_final_firmware` — 로드셀 + 판정 + LED 링 + 배터리/USB 감지 + 더블탭을 한 스케치로 묶은 최종 펌웨어.
핀 맵은 이 폴더의 `pins_revz.h` (01~08 의 `common/pins.h` 와 다름).

| 기능 | GPIO |
|---|---|
| HX711 DOUT / PD_SCK | 7 / 10 |
| MPU-6050 SDA / SCL / INT | 4 / 5 / 0 |
| 배터리 분배(30k/30k) | 1 |
| Tare 버튼 | 3 |
| WS2812B DIN | 6 |
| VIN_DET (USB 5V 감지, 11k/20k) | 20 |

처음 쓸 때: 시리얼(115200)에서 `t`(빈 받침대) → `c <g>`(기준 무게) → `s`(저장). 그래프는 `loadcell_viewer.html`.
OLED(0x3C)는 MPU 와 같은 I2C(SDA=4, SCL=5)에 연결. 평소 꺼져 있다가 이벤트 때 켜짐 (o <초> 로 시간 조정).
