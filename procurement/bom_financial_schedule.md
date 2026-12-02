# Bill of Materials (BOM) & Budget

**Owner:** systems-expert · **Updated:** 2026-11-03 · All totals come from `python procurement/sync_bom.py`
(the same script syncs `SmartBottle_Component_BOM.xlsx`). Amounts in KRW incl. 10 % VAT unless stated.

**Purchasing status (user, 2026-11-03):** the Tier 0 prototype (`docs/PROJECT_STATE.md` §2.5, "rev Z" power,
USB-C charging at the stock 1 A) needs **no further purchases**. M4/M5 screws are in hand (cost not recorded);
the tare switch is the lab-kit 12 × 12 mm switch. The parts in section 2.1 are **Tier 2 optional** only.

## 1. Budget summary

| Line | KRW | Note |
|---|---:|---|
| Budget cap | 300,000 | |
| Order 1 (DeviceMart): goods excl. VAT | 73,560 | **received 2026-10-26** |
| Order 1: goods incl. VAT | 80,916 | |
| Order 1: shipping | 3,000 | |
| **Order 1 total (committed, recorded)** | **83,916** | |
| — of which OLED, ordered but dropped from the design | 10,780 | sunk; kept as a bench aid only |
| **Reserve after Order 1 (recorded spend only)** | **216,084** | |
| M4/M5 screws in hand (section 3), cost not recorded | 3,000 | **estimate**, carried to keep the reserve conservative |
| **Reserve after the screws** | **213,084** | **estimate** |
| Tier 2 optional parts (section 2.1), only if Tier 2 is built and the lab bins lack them | 4,400 | **estimate**, worst case |
| Reserve if every Tier 2 part is bought | 208,684 | **estimate** |

Lab-kit reuse (breadboards, jumpers) avoided about ₩12,000 of purchases. **Every printed part is PLA** (user
decision 2026-10-26: no ASA, no TPU). PLA comes from lab stock for the lab PLA printers (decided 2026-10-17), so
filament is not planned spend; the earlier ₩70,000 filament estimate is gone. The ERM motor was dropped (2026-10-17) and is not bought.

## 2. Order 1 — DeviceMart (placed)

All 11 items shipped together from DeviceMart. **Received 2026-10-26**; incoming inspection (bench step B0) in progress.
Item 8 (TP4056) is used at its **stock 1 A** (R_PROG 1.2 kΩ, decided 2026-11-03); item 7 (Qi set) is Tier 2 only.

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
| **TOTAL** | | **100% DeviceMart Consolidated Basket (incl. 10% VAT & Shipping)** | | | | **₩83,916** | | | *(Reserve after Order 1, recorded spend only: ₩216,084; after the screws in hand ₩213,084, estimate — see §1)* |

---

### 2.1 Tier 2 optional parts (not bought; Tier 0 needs none)

Tier 0 uses the zero-purchase **"rev Z"** power architecture (`docs/PROJECT_STATE.md` §2.3, `docs/interfaces.md` §3):
no power path, no ring switch, USB-C charging only, VIN_DET and battery dividers from lab-kit resistors
(330 Ω / 1 kΩ / 10 kΩ, `lab_kits_inventory.md`). The rev C parts below (`electronics/schematics.md` §3) are needed
only for **Tier 2** (Qi charging, ≈8-day runtime). O38 is closed for Tier 0. If Tier 2 is started, ask the SKKU lab
bins first and buy only what is missing. Prices are **estimates** incl. VAT, not quotes; worst case if everything
is bought: **₩4,400** (`sync_bom.py`, sheet `Tier2_Optional_Parts`). Note: Q1–Q3 are SOT-23 parts; the team does
not do fine-pitch SMD work (PROJECT_STATE §2.3), so adapters (P10) or dead-bug soldering are required.

| Item | Component | Qty | Role (Tier 2) | Serves | Est. total (estimate) |
|:-:|---|:-:|---|---|--:|
| P1 | 1N5819 / SS14 Schottky | 2 | D1 Qi/USB OR-ing, D2 power-path load diode | Qi parts of R11/R17/R20 | ₩300 |
| P2 | Ferrite bead 600 Ω @ 100 MHz (or 0 Ω) | 1 | AGND–DGND star point (Tier 0: 0 Ω wire link) | R12 | ₩400 |
| P3 | 10 µF + 100 nF | 1 set | Extra HX711 AVDD decoupling (Tier 0: module's own caps, *assumed* adequate) | R4, R12 | ₩400 |
| P4 | 220 µF ≥ 6.3 V electrolytic + 100 nF (in kit) | 1 set | WS2812B bulk cap (the 330 Ω DIN resistor is in the lab kit) | R12 | ₩500 |
| P7 | 100 kΩ | 2 | Battery divider to GPIO1 (Tier 0: kit 10 kΩ, ≈0.2 mA drain) | R18 | ₩0 (lab stock, assumed) |
| P8 | P-FET AO3401A-class (SOT-23) | 2 | Q1 power path (O13), Q2 LED-ring switch (RING_EN) | R18 (≈8 days), R17 on Qi | ₩1,000 |
| P9 | N-FET 2N7002-class (SOT-23) | 1 | Q3 ring-switch level shift | R18 | ₩300 |
| P10 | SOT-23 → DIP adapter | 3 | Breadboard / perfboard mounting of Q1–Q3 (or dead-bug solder) | — | ₩1,500 |

Rev D additions (O42: D3 1N5819, 4.7 nF, 100 kΩ soft start) are deferred to Tier 2 and not priced.

**Removed 2026-11-03:** P6 2.4 kΩ R_PROG resistor. The prototype charges at the module's stock **1 A**
(R_PROG 1.2 kΩ kept): the team cannot rework a 0603 resistor with the lab tools.

**Removed 2026-10-26:** P5 silicone thermal pad over the Qi coil. O18 (2026-10-17) decided **no conductive
pad**: it would carry heat into the load cell; an air gap ≥ 3 mm or a PLA wall is used instead.
Dropped 2026-10-17 and not bought: 1027 ERM motor, LDR (lab-kit CdS cells not used), 74AHCT125 level shifter.

---

## 3. Extras in hand (bought outside Order 1)

**M4/M5 screws are in hand (2026-11-03, O40 closed: M4/M5 used, not M3).** The cost was **not recorded**; the
script carries an **estimate** of ₩1,500 per item (no shipping) so the reserve stays conservative. Replace it with
the receipt value if one turns up. Still measure the load-cell threads at bench step B0 before final assembly.

| Item | Spec | Qty | Cost (estimate) | Purpose | Status |
|---|---|:-:|---:|---|---|
| M4×10 socket screw | SUS304 | 2 | ₩1,500 | Load-cell live end, from the cup floor | in hand, cost not recorded |
| M5×10 socket screw | SUS304 | 1 | ₩1,500 | Load-cell fixed end, from below | in hand, cost not recorded |
| **Total** | | | **₩3,000** | | **estimate** |

**No other purchases for Tier 0:**
- Tare switch: lab-kit 12 × 12 mm tactile switch (C12/O37 decided 2026-11-03: the Part 5 pocket is enlarged in the next CAD round); no 6 × 6 switch bought.
- Filament: every printed part is **PLA** (2026-10-26), lab stock on the lab PLA machines (X1C No.03–10,
  H2S No.11–13). If the lab cannot supply it (O20), a 1 kg PLA spool would come from the reserve (not quoted).
- O-rings / rubber feet (O39) are not needed by the v4.3E cup + sleeve; the foot element 5F stays open
  (PLA part or self-adhesive feet from lab stock). Not priced.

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
