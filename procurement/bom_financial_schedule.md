# Bill of Materials (BOM) & Budget

**Owner:** systems-expert · **Updated:** 2026-10-26 · All totals come from `python procurement/sync_bom.py`
(the same script syncs `SmartBottle_Component_BOM.xlsx`). Amounts in KRW incl. 10 % VAT unless stated.

## 1. Budget summary

| Line | KRW | Note |
|---|---:|---|
| Budget cap | 300,000 | |
| Order 1 (DeviceMart): goods excl. VAT | 73,560 | **received 2026-10-26** |
| Order 1: goods incl. VAT | 80,916 | |
| Order 1: shipping | 3,000 | |
| **Order 1 total (committed)** | **83,916** | |
| — of which OLED, ordered but dropped from the design | 10,780 | sunk; kept as a bench aid only |
| **Reserve after Order 1** | **216,084** | |
| Planned v4 extras (section 3): M4/M5 screws + shipping | 6,000 | **estimate** |
| **Reserve after planned purchases** | **210,084** | **estimate** |
| Lab-bin-first parts (section 2.1), only if the lab bins lack them | 4,500 | **estimate**, worst case |
| Reserve if every lab-bin part is bought | 205,584 | **estimate** |

Lab-kit reuse (breadboards, jumpers) avoided about ₩12,000 of purchases. **Every printed part is PLA** (user
decision 2026-10-26: no ASA, no TPU). PLA comes from lab stock for the lab PLA printers (decided 2026-10-17), so
filament is not planned spend; the earlier ₩70,000 filament estimate is gone. The ERM motor was dropped (2026-10-17) and is not bought.

## 2. Order 1 — DeviceMart (placed)

All 11 items shipped together from DeviceMart. **Received 2026-10-26**; incoming inspection (bench step B0) not done yet.

| # | Subsystem | DeviceMart Product Name & Model | Part No. (Seq) | Unit Price (excl. VAT) | Qty | Total (incl. VAT) | DeviceMart Direct Link | Coupang Reference | Engineering Application & Rationale |
| :-: | :--- | :--- | :---: | :-: | :-: | :-: | :-: | :--- | :--- |
| **1** | **Main MCU** | ESP32-C3 SuperMini 개발보드 블랙 헤더 납땜 `[CMODULE-12]` | **15193215** | ₩7,500 | 2 | ₩16,500 | [DeviceMart 15193215](https://www.devicemart.co.kr/goods/view?no=15193215) | [Coupang Link](https://www.coupang.com/vp/products/8690455653) | Type-C, BLE 5.0, WiFi. Pre-soldered header pins (1 for prototype + 1 backup) |
| **2** | **Light Ring** | 24 x WS2812B 5050 RGB LED 모듈 RING-Black `[SZH-LD088]` | **1326932** | ₩2,000 | 1 | ₩2,200 | [DeviceMart 1326932](https://www.devicemart.co.kr/goods/view?no=1326932) | [Coupang Link](https://www.coupang.com/vp/products/1138274594) | Circular light engine ($\varnothing 86\text{ mm}$ OD). Provides 360° radial hydration progress halo |
| **3** | **Load Cell** | 4선 로드셀 압력 무게센서 1Kg `[VLT-LCS002]` | **15961057** | ₩6,600 | 1 | ₩7,260 | [DeviceMart 15961057](https://www.devicemart.co.kr/goods/view?no=15961057) | [Coupang Link](https://www.coupang.com/vp/products/7206616233) | Straight-bar strain gauge (1kg rated capacity, $\pm 0.5\text{g}$ precision) |
| **4** | **ADC Breakout** | HX711 로드셀 측정 24비트 AD 컨버터 모듈 `[SZH-SSBH-016]` | **1327440** | ₩1,700 | 1 | ₩1,870 | [DeviceMart 1327440](https://www.devicemart.co.kr/goods/view?no=1327440) | In Coupang combo | 24-bit differential ADC for high-resolution strain gauge signal amplification |
| **5** | **Motion IMU** | MPU-6050 6축 자이로 가속도 센서 모듈 GY-521 `[SZH-EK007]` | **1247052** | ₩4,500 | 1 | ₩4,950 | [DeviceMart 1247052](https://www.devicemart.co.kr/goods/view?no=1247052) | [Coupang Link](https://www.coupang.com/vp/products/7495384721) | I2C 6-axis IMU. Dynamic motion vs steady rest filter for load cell gating |
| **6** | **Display** | 0.96인치 I2C OLED 디스플레이 모듈 (WHITE) `[DIS060010]` | **1311755** | ₩9,800 | 1 | ₩10,780 | [DeviceMart 1311755](https://www.devicemart.co.kr/goods/view?no=1311755) | [Coupang Link](https://www.coupang.com/vp/products/8284052943) | **Dropped 2026-10-12** (no exterior surface in CAD v4). Ordered before the decision; spend kept on record; usable as a bench debug display only. |
| **7** | **Wireless Power** | 5V 1A 무선충전모듈 세트 (송신+수신) `[SZH-EK376]` | **12242275** | ₩8,000 | 1 | ₩8,800 | [DeviceMart 12242275](https://www.devicemart.co.kr/goods/view?no=12242275) | [Coupang Link](https://www.coupang.com/vp/products/6538885252) | $\varnothing 40\text{ mm}$ coil fits Part 5 base cavity ($\varnothing 49\text{ mm}$). Includes BOTH TX and RX coils! |
| **8** | **Battery Charger** | TP4056 리튬배터리 충전모듈 3.7V 1A (USB-C) `[SZH-LIP001]` | **14480641** | ₩980 | 2 | ₩2,156 | [DeviceMart 14480641](https://www.devicemart.co.kr/goods/view?no=14480641) | [Coupang Link](https://www.coupang.com/vp/products/1171705109) | USB-C Li-Ion charge controller with onboard battery protection circuit |
| **9** | **Battery** | 1000mAh KC인증 리튬폴리머 배터리 `[TW102050]` | **1376863** | ₩5,500 | 1 | ₩6,050 | [DeviceMart 1376863](https://www.devicemart.co.kr/goods/view?no=1376863) | [Coupang Link](https://www.coupang.com/vp/products/8732089811) | KC safety-certified 3.7V LiPo pouch cell with integrated PCM protection |
| **10** | **Fastener Kit (M3)** | 육각렌치볼트 유두 스텐 M3 12종 세트 W101 | **16034645** | ₩12,500 | 1 | ₩13,750 | [DeviceMart 16034645](https://www.devicemart.co.kr/goods/view?no=16034645) | [Coupang Link](https://www.coupang.com/vp/products/5728622650) | Stainless SUS304 M3 socket head cap screws (12 lengths: 4–30mm) + M3 nuts |
| **11** | **Threaded Inserts** | 인서트(Spredsert) M3X5 (Brass threaded inserts) | **1067969** | ₩600 | 10 | ₩6,600 | [DeviceMart 1067969](https://www.devicemart.co.kr/goods/view?no=1067969) | [Coupang Link](https://www.coupang.com) | AMTEC Spredsert M3×5 brass press-in inserts for Part 4 (hole size to confirm with a test coupon, O5) |
| **12** | **Lab Kit Reused** | MB-102 Solderless Breadboards (830 tie-point, 2 units) | *LAB-KIT* | ₩0 | 2 | ₩0 | Reused from Lab Kits | - | In stock across the 2 provided SKKU lab starter kits |
| **13** | **Lab Kit Reused** | Dupont Jumpers & Flexible Breadboard Wires (170+ pcs) | *LAB-KIT* | ₩0 | 1 | ₩0 | Reused from Lab Kits | - | In stock across the 2 provided SKKU lab starter kits |
| **TOTAL** | | **100% DeviceMart Consolidated Basket (incl. 10% VAT & Shipping)** | | | | **₩83,916** | | | *(Reserved Contingency: ₩216,084 KRW)* |

---

### 2.1 Lab-bin-first parts (not purchased yet)

Electronics specifies these (`electronics/schematics.md` §3, `electronics/components_datasheets.md` §8). Ask the
SKKU lab bins first (O38, bench step B0.10); buy only what is missing. Prices are **estimates** incl. VAT, not
quotes; worst case if everything is bought: **₩4,500** (`sync_bom.py`, sheet `Lab_Bin_First_Parts`). If bought
together with the M4/M5 screws (section 3), no extra shipping.

| Item | Component | Qty | Role | Est. total (estimate) |
|:-:|---|:-:|---|--:|
| P1 | 1N5819 / SS14 Schottky | 2 | D1 Qi/USB OR-ing, D2 power-path load diode | ₩300 |
| P2 | Ferrite bead 600 Ω @ 100 MHz (or 0 Ω) | 1 | AGND–DGND star point | ₩400 |
| P3 | 10 µF + 100 nF | 1 set | HX711 AVDD decoupling | ₩400 |
| P4 | 470 µF ≥ 6.3 V electrolytic + 100 nF, 330 Ω | 1 set | WS2812B ring supply bulk cap and DIN series resistor (no level shifter, rev B) | ₩500 |
| P6 | 2.4 kΩ SMD resistor (TP4056 module footprint, 0603 assumed) | 2 | R_PROG swap → 500 mA, both TP4056 modules | ₩100 |
| P7 | 100 kΩ | 2 | Battery divider to GPIO1 (not in the lab-kit list) | ₩0 (lab stock, assumed) |
| P8 | P-FET AO3401A-class (SOT-23) | 2 | Q1 power path (O13), Q2 LED-ring switch (RING_EN) | ₩1,000 |
| P9 | N-FET 2N7002-class (SOT-23) | 1 | Q3 ring-switch level shift | ₩300 |
| P10 | SOT-23 → DIP adapter | 3 | Breadboard / perfboard mounting of Q1–Q3 (or dead-bug solder) | ₩1,500 |

**Removed 2026-10-26:** P5 silicone thermal pad over the Qi coil. O18 (2026-10-17) decided **no conductive
pad**: it would carry heat into the load cell; an air gap ≥ 3 mm or a PLA wall is used instead.
Dropped 2026-10-17 and not bought: 1027 ERM motor, LDR (lab-kit CdS cells not used), 74AHCT125 level shifter.

---

## 3. Planned v4 purchases (estimates — replace with real quotes)

Needed by CAD v4 (`mechanical/v4_design_review.md` §5). Prices are **estimates** incl. VAT, not quotes.
Filament is **not** bought: every printed part is **PLA** (2026-10-26), printed on the lab PLA machines
(X1C No.03–10, H2S No.11–13) from lab stock. Lab PLA supply and booking rules are still to be confirmed (O20); if
the lab cannot supply it, a 1 kg PLA spool would come from the reserve (price not quoted yet).

**Screws under review:** M4×10 ×2 and M5×10 ×1 stay planned for now, but mechanical is studying an M3-only
load-cell fixing (`mechanical/proposals/m3_only_fixings.md`). Confirm the load-cell threads at bench step B0.9
before buying.

| Item | Spec | Qty | Unit (estimate) | Total (estimate) | Purpose |
|---|---|:-:|---:|---:|---|
| M4×10 socket screw | SUS304, pack (need 2) | 1 | ₩1,500 | ₩1,500 | Load-cell live end, from the tumbler floor (under review: M3-only study) |
| M5×10 socket screw | SUS304, pack (need 1) | 1 | ₩1,500 | ₩1,500 | Load-cell fixed end, from below (under review: M3-only study) |
| Shipping | one order (₩0 if bought in person) | 1 | ₩3,000 | ₩3,000 | |
| **Total** | | | | **₩6,000** | |

---

## 4. Order 1 cart list (historical — order received 2026-10-26)

DeviceMart BOM tool (devicemart.co.kr/bom), product number and quantity:
   ```text
   15193215, 2
   1326932, 1
   15961057, 1
   1327440, 1
   1247052, 1
   1311755, 1
   12242275, 1
   14480641, 2
   1376863, 1
   16034645, 1
   1067969, 10
   ```
