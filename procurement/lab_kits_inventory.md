# Inventory List: 2x ICBanq / Eduino "아두이노 올인원 키트" (Arduino All-in-One Starter Kit)

This document maps the exact inventory of the **2 official Arduino starter kits** (`아두이노 올인원키트` / `에듀이노 스타터키트 종합편 F-3`) provided to the team in the SKKU engineering laboratory.

The objective is to establish:
1. **Available Hardware**: Complete inventory of 43 component types $\times 2 = 86+$ units/modules.
2. **Reused Hardware (Direct Budget Savings)**: Components eliminated from the external purchase order.
3. **Benchtop Prototyping Assets**: Parts used for testing and calibration on the laboratory bench.
4. **Physical Suitability**: Why certain components (e.g., standard Arduino Uno) are not suitable for the internal $\varnothing 86\text{ mm}$ SmartBottle puck.

---

![ICBanQ Eduino Arduino All-in-One Kit](assets/arduino_kit_icbanq.jpg)

## 1. Master Component Inventory (2 Kits Total)

Each kit box measures $231\text{ mm} \times 162\text{ mm} \times 58\text{ mm}$ and contains the following 43 cataloged items:

| # | Korean Name (품명) | Technical / English Specification | Category | Qty per Kit | Total Qty (2 Kits) | SmartBottle Status | Purpose & Application |
| :-: | :--- | :--- | :--- | :-: | :-: | :---: | :--- |
| **1** | **브레드보드 830홀** | MB-102 Full-Size Solderless Breadboard (830 tie-point) | Prototyping | 1 | **2** | **REPLACES PURCHASE** | **Saves ₩5,500 KRW!** Provides 2 full-size breadboards for solderless benchtop prototyping. |
| **2** | **점퍼케이블 암·수 20cm** | Dupont Jumper Wires Female-to-Male (20 cm) | Wires | 20 | **40** | **REPLACES PURCHASE** | **Saves ₩6,500 KRW!** Plug-and-play wiring between breakout boards and breadboards. |
| **3** | **브레드보드용 점퍼케이블 세트** | Flexible Breadboard Jumpers Male-to-Male (65 pcs bundle) | Wires | 1 bundle | **2 bundles (130 pcs)** | **REPLACES PURCHASE** | Male-to-male flexible wires for internal breadboard bus rails. |
| **4** | **핀 헤더 (40-pin)** | Breakable Male Pin Header Strip (2.54mm pitch) | Connectors | 2 | **4** | **REPLACES PURCHASE** | Cuttable header pins to convert F-M jumpers into F-F or solderless tap points. |
| **5** | **저항 220Ω** | 220Ω 1/4W 5% Carbon Film Resistors | Components | 10 | **20** | **REPLACES PURCHASE** | Current-limiting resistors for LEDs and indicator circuits. |
| **6** | **저항 330Ω** | 330Ω 1/4W 5% Carbon Film Resistors | Components | 10 | **20** | **REPLACES PURCHASE** | Recommended series damping resistor for the WS2812B DIN line (clamps ringing spikes). |
| **7** | **저항 1KΩ** | 1kΩ 1/4W 5% Carbon Film Resistors | Components | 10 | **20** | **REPLACES PURCHASE** | Sensor dividers and general use (the ERM/haptic MOSFET was dropped 2026-10-17). |
| **8** | **저항 10KΩ** | 10kΩ 1/4W 5% Carbon Film Resistors | Components | 10 | **20** | **REPLACES PURCHASE** | I2C pull-ups and tare-button pull-up if needed (motor-control use dropped with the ERM, 2026-10-17). |
| **9** | **택트 스위치** | 12×12mm Tactile Pushbutton Switches | Switches | 5 | **10** | **USED IN PRODUCT** | Tare / progress button in the prototype (user 2026-11-03, O37); Part 5 pocket enlarged for 12 × 12 in the next CAD round. |
| **10** | **스위치 캡 (원형)** | Round Yellow Ergonomic Switch Caps | Hardware | 5 | **10** | **BENCH PROTOTYPING** | Ergonomic yellow caps mounted to tactile switches for chassis testing. |
| **11** | **1602 LCD (I2C 제어)** | 1602 Alphanumeric LCD Display with I2C Backpack | Display | 1 | **2** | **BENCH PROTOTYPING** | Diagnostic display for live gross weights, tare offsets, and IMU tilt during lab testing. |
| **12** | **수동 부저 (Passive Buzzer)** | Passive Piezoelectric Buzzer Diaphragm | Audio | 1 | **2** | **NOT USED** | Silent product requirement: no buzzer in the design. |
| **13** | **능동 부저 (Active Buzzer)** | Active 5V Buzzer (Internal Oscillator) | Audio | 1 | **2** | **NOT USED** | Silent product requirement: no buzzer in the design. |
| **14** | **RGB 색상 LED 모듈** | 4-Pin RGB LED Module | Lighting | 1 | **2** | **BENCH PROTOTYPING** | Rapid color test before wiring the 24-pixel circular LED ring. |
| **15** | **LED 5mm (Red, Green, Blue)** | 5mm Diffused LEDs (10 Red, 10 Green, 10 Blue) | Components | 30 | **60** | **BENCH PROTOTYPING** | Breadboard logic state indicators (e.g. BLE connected, sampling active). |
| **16** | **온·습도 센서 DHT-11** | DHT-11 Digital Temperature & Humidity Sensor | Sensor | 1 | **2** | **FUTURE ROADMAP** | Measures ambient lab temp/humidity for environmental hydration algorithms. |
| **17** | **RFID-RC522 리더기 세트** | MFRC522 RFID Reader + White Card + Blue Key Fob | RFID | 1 set | **2 sets** | **FUTURE ROADMAP** | Multi-user identification concept for shared lab desk environments. |
| **18** | **조도 센서 (CdS)** | 5mm Photoconductive Cell / LDR | Sensor | 3 | **6** | **NOT USED** | Not used: LDR dropped from the design 2026-10-17 (needs a window and sees its own LEDs). |
| **19** | **가변저항 10K** | 10kΩ Rotary Potentiometer with Knob | Input | 1 | **2** | **BENCH PROTOTYPING** | Simulates analog sensor signals during firmware ADC algorithm development. |
| **20** | **멀티 박스 중형** | Transparent Hard Plastic Case ($231 \times 162 \times 58\text{ mm}$) | Storage | 1 | **2** | **LAB STORAGE** | Houses and protects all SmartBottle prototyping boards, sensors, and parts. |
| **21** | **저항 코드표** | 4-Band Resistor Color Code Card | Reference | 1 | **2** | **LAB REFERENCE** | Quick bench reference for resistor values. |
| **22** | **우노 SMD R3** | Arduino Uno SMD R3 Clone (CH340G) | MCU | 1 | **2** | **NOT SUITABLE FOR PUCK** | Too bulky ($68.6 \times 53.4\text{ mm}$), 5V only, no BLE. Replaced by ESP32-C3 SuperMini. |
| **23** | **USB B 케이블 50cm** | USB Type-A to Type-B Cable | Cable | 1 | **2** | **NOT SUITABLE FOR PUCK** | Uno programming only. ESP32-C3 uses native USB Type-C. |
| **24** | **기울기 센서 (볼스위치)** | SW-520D Metal Ball Tilt Switch | Sensor | 2 | **4** | **NOT SUITABLE FOR PUCK** | Binary shake contact only; cannot measure precise continuous inclination angle like MPU-6050. |
| **25** | **8×8 도트 매트릭스** | 8×8 Red LED Matrix (1088AS) | Display | 1 | **2** | **NOT SUITABLE FOR PUCK** | Square footprint; incompatible with the circular puck geometry. |
| **26** | **7 세그먼트 (1-Digit)** | 1-Digit 7-Segment LED Display | Display | 1 | **2** | **NOT APPLICABLE** | No exterior display surface in CAD v4 (OLED also dropped). |
| **27** | **7 세그먼트 (4-Digit)** | 4-Digit 7-Segment LED Display | Display | 1 | **2** | **NOT APPLICABLE** | No exterior display surface in CAD v4. |
| **28** | **SG-90 서보 모터** | SG90 9g Micro-Servo Motor with Horns | Actuator | 1 | **2** | **EXPERIMENTAL** | Reserved for future motorized sanitary lid exploration. |
| **29** | **스텝 모터 + 드라이버** | 28BYJ-48 Stepper Motor + ULN2003 Driver Board | Motor | 1 | **2** | **NOT APPLICABLE** | No rotational motor required in the base. |
| **30** | **소리 감지 센서** | Microphone Sound Detector Module | Sensor | 1 | **2** | **NOT APPLICABLE** | Acoustic sensing not required for weight/tilt tracking. |
| **31** | **1채널 릴레이 모듈** | 1-Channel 5V Relay Module (10A 250V) | Actuator | 1 | **2** | **NOT APPLICABLE** | High-voltage AC relay; SmartBottle runs on 3.7V LiPo DC. |
| **32** | **매트릭스 키패드** | 4×4 Matrix Pushbutton Keypad | Input | 1 | **2** | **NOT APPLICABLE** | Physical matrix keypad does not fit puck enclosure. |
| **33** | **수분 수위 센서** | Analog Resistance Water Level Sensor | Sensor | 1 | **2** | **NOT APPLICABLE** | Exposed PCB traces violate strict food safety isolation principles. |
| **34** | **조이스틱 모듈** | 2-Axis Analog Joystick | Input | 1 | **2** | **NOT APPLICABLE** | Not applicable to hydration vessel. |
| **35** | **RTC 모듈 (DS1302)** | DS1302 Real-Time Clock Module | Clock | 1 | **2** | **NOT APPLICABLE** | ESP32-C3 has an internal RTC synchronized via BLE/NTP. |
| **36** | **불꽃 감지 센서** | Infrared Flame Sensor | Sensor | 1 | **2** | **NOT APPLICABLE** | Flame detection not applicable. |
| **37** | **적외선 수신 센서** | 1838 IR Receiver (38kHz) | Sensor | 1 | **2** | **NOT APPLICABLE** | Wireless telemetry is handled via Bluetooth 5.0 (BLE). |
| **38** | **적외선 리모컨** | 21-Button IR Remote Control | Input | 1 | **2** | **NOT APPLICABLE** | Remote control not applicable. |
| **39** | **점퍼핀** | Mini Jumpers / Shorting Links | Connectors | 5 | **10** | **LAB HARDWARE** | Auxiliary breadboard shunts. |
| **40** | **배터리 커넥터 9V** | 9V Battery Snap to DC 2.1mm Barrel Jack | Power | 1 | **2** | **NOT APPLICABLE** | Obsolete 9V snap; SmartBottle runs on 3.7V rechargeable LiPo. |

---

## 2. Direct Budget Savings: What We Do NOT Need to Purchase

Reusing components from the 2 starter kits enabled immediate eliminations from the procurement schedule:

1. **Solderless Breadboards**:
   * Initial plan: Purchase 2 units of 400 tie-point breadboards for ₩5,500 KRW.
   * **Savings: ₩5,500 KRW saved!**
   * We instead utilize **2 full-size MB-102 breadboards (830 tie-points each)**, offering substantially greater surface area for concurrent placement of the ESP32-C3, HX711 ADC, MPU-6050, LED ring and jumpers.
2. **Dupont Jumper Wire Bundle**:
   * Initial plan: Purchase a 120-piece wire bundle for ₩6,500 KRW.
   * **Savings: ₩6,500 KRW saved!**
   * We already have **40 Female-to-Male jumpers**, **130 Male-to-Male flexible wires**, and **4x 40-pin header strips**, completely covering all breadboard connections.

> [!TIP]
> **Total Direct Savings: ₩12,000 KRW!**  
> These savings directly funded the complete **5V 1A Wireless Inductive Power Set** on DeviceMart!

---

## 3. Dedicated Hardware Still Required via External Procurement

General Arduino educational starter kits do **not** contain the specialized, compact components required for the SmartBottle:

1. **ESP32-C3 SuperMini (2 units)** `[15193215]`:
   * The kits only contain full-sized Arduino Uno boards ($68.6 \times 53.4\text{ mm}$), which are physically far too large for the $\varnothing 86.0\text{ mm}$ puck, operate at 5V logic, and lack Bluetooth. The ultra-compact ESP32-C3 ($22.5 \times 18.0\text{ mm}$) provides RISC-V compute, 3.3V logic, and BLE 5.0.
2. **WS2812B 24-Bit Circular RGB LED Ring** `[1326932]`:
   * The kits only have discrete 5mm LEDs. The circular 24-pixel ring matches the $\varnothing 86.0\text{ mm}$ puck outer diameter perfectly.
3. **1kg Micro Straight-Bar Load Cell** `[15961057]` & **HX711 24-Bit ADC** `[1327440]`:
   * Precision strain-gauge weighing hardware is absent from general starter kits.
4. **MPU-6050 6-Axis IMU (GY-521)** `[1247052]`:
   * The kits only provide a binary tilt switch (SW-520D), which cannot compute continuous inclination angles or implement kinematic acceleration gating.
5. **1000mAh 3.7V LiPo Battery** `[1376863]` & **TP4056 USB-C Charger** `[14480641]`:
   * Dedicated rechargeable power management for portable operation.
6. **5V 1A Wireless Charging Module Set (TX + RX)** `[12242275]`:
   * Transmitter coil and $\varnothing 40\text{ mm}$ receiver coil engineered to fit into the Part 5 base cavity ($\varnothing 49\text{ mm}$).
7. **M3 SUS304 Socket Bolt Kit** `[16034645]` & **M3x5mm Brass Heat-Set Inserts** `[1067969]`:
   * Essential mechanical hardware for fastening the load cell and 3D-printed chassis tiers.

---

## 4. Procurement Package Consolidation

All required items are consolidated into a **single 11-line order on DeviceMart (`devicemart.co.kr`)**:
* **Order Subtotal (excl. VAT)**: ₩73,560 KRW
* **Total Order (incl. 10% VAT & ₩3,000 nationwide shipping)**: **₩83,916 KRW**
* **Remaining Budget Reserve**: **₩216,084 KRW** after Order 1 (72.0 % of the cap). M4/M5 screws in hand (cost not recorded, estimate) and Tier 2 optional parts: see `bom_financial_schedule.md` §1 (`sync_bom.py`). Tier 0 (2026-11-03) buys nothing more: kit resistors serve the rev Z dividers and the 330 Ω DIN resistor. Filament (PLA only, 2026-10-26) comes from lab stock.
