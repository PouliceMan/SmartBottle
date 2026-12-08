# SmartBottle — Project State (single source of truth)

**Owner:** Orchestrator. Experts propose changes to this file in their report; the orchestrator applies them.
**Rule:** If any other document disagrees with this file, this file wins and the other document is wrong.
**Last updated:** 2026-12-07

---

## 1. Milestones

| Date | Milestone | Status |
|---|---|---|
| 2026-10-12 | CAD v4 built (SolidWorks, Python-scripted) | Done |
| 2026-10-19 (Mon) | Progress presentation in EQI2008 class | Past (outcome / teacher feedback not recorded yet) |
| ≤2026-10-26 | DeviceMart order received | **Arrived**; nothing printed yet |
| **2026-10-26** | **Stage 2 day 1 (no printing):** B0 incoming inspection incl. load-cell hole check for M3, bench B1/B7/B5/B4/B6 on USB, B2 if a soldering station is free; decisions O39–O41. Live checklist + results: https://claude.ai/artifact/XfJxBAatWybw56hSa6oNpb (db collection `progress`, one doc per step id) | In progress |
| **2026-10-28** | **First print, 3 × H2S, 3 h slot:** plates A/B/C of v4.3E (operator sheet, archived: `mechanical/archive/print/TODAY_2026-10-28.md`), then gauge-ring fit test → sleeve rebuild to the real tumbler OD | In progress |
| After FETs arrive | B2b power path, B3 battery MCU, ring switch, main sketch on battery | **Superseded 2026-11-03:** Tier 0 needs no FETs (§2.5); this is Tier 2 only |
| **2026-12-01** | **Tier 0 prototype complete** (§2.5): assembled base on battery, USB-C charging, weighing + tare + ring, MVF firmware | Target (user, 2026-11-03) |
| Course final demo / report | Date not known yet | **Unknown: user to supply** |

---

## 2. Current baseline (what is true now)

### 2.1 Product concept
Hydration monitor base: a COTS tumbler (Ø70–74 mm) sits in a floating cradle that rests only on a
straight-bar load cell. An IMU gates weight samples to rest periods. Feedback via a WS2812B light ring
and the phone app (BLE). Power: 1-cell LiPo + TP4056 (USB-C) + Qi wireless RX. Fluid touches only the COTS tumbler.

### 2.2 Mechanical — CAD v4.3E concept E, v4.2 kept as fallback (authoritative: `mechanical/v4_design_review.md`, §13 for v4.3E)
**Final (user, 2026-12-07): the v4.2 collet + clamp collar is the cradle of the finished build; v4.3E concept E is no longer used. Rows marked *(v4.2)* now describe the final cradle; v4.3E rows are history until this section is rewritten.** Previously: rows marked *(v4.2)* describe the collet fallback only; v4.3E replaces the collet/collar/grip ring with a crush-rib sleeve (see "Current CAD").

| Item | Value |
|---|---|
| CAD tool | **SolidWorks 2025, driven by Python** (current: `mechanical/scripts/build_smartbottle_v4_3E.py`, built on the v4.2/v4.1/v4/v3 builders). **Onshape is no longer used.** |
| Outer diameter | Ø86 mm |
| Base (Part 5) height | 14 mm (grown to fit TW102050 battery) |
| Total height | **72.0 mm (v4.3E cup rim)**. *(v4.2 fallback: 72 at finger tips; collar top 78.5 open / 72.5 clamped)* |
| Grip *(v4.2)* | Adjustable collet: 12 fingers × 1.8 mm × 20 mm, 20° cone, RH thread P3, **PLA**. The TPU grip ring is dropped; proposal (O39): **NBR O-ring in the unchanged finger-tip groove** (CS 1.5/2.0/2.5 → contact ID ≈74.2/73.2/72.2, chosen from T3). Grip range ≈Ø70.3–73.6 (design); PLA hard constraints H1–H4 in `mechanical/custom_parts_dfm.md` |
| Load cell | VLT-LCS002, real size **80 × 12.7 × 12.7 mm**, fixed end **M5**, live end **M4** |
| Overload stop | 0.35 mm gap under live end (measured in v4.2 assembly: 0.350) |
| Lift-off stop | Bayonet keys in Part 4 keyways; 0.4 mm up gap (measured in v4.2: 0.400); key down gap 1.0 so keys never carry compression |
| Skirt radial gap | ≈1.0 mm; skirt ↔ load-cell corner 0.9 mm in v4.1 (adequacy to be checked on the first PLA print, O9) |
| Current CAD | **v4.3E concept E** (2026-10-28): `build_smartbottle_v4_3E.py`. v4.2 lower half (boss face 12.70, keys, skirt, M4 counterbores, O31 scallop) + rigid PLA cup (bore Ø79, wall 3.5) + swappable sleeve (8 crush ribs, 0.25 interference, twist-lock lugs, 0.4 play), default ID Ø72.0; rebuild `--tumbler-od <OD>`. 0 interferences, gaps 0.350 / 0.400 / 1.000 / 1.000. Height 72.0. Exports `cad_models/exports/v4.3E/`. Parts 1B collar / 1C grip ring / 1D tray not used. v4.2 kept as fallback |
| Materials | **All printed parts PLA** (user decision 2026-10-26; no ASA, no TPU). Elastomer functions move to COTS O-rings / rubber feet (O39, to buy) |
| Parts *(v4.2)* | Part 1 Cradle, Part 1B Clamp collar, Part 1C grip element (**pending O39**: NBR O-ring proposed), Part 1D floor tray (PLA, same STL, pending approval), Part 2 Diffuser ring (v3 file reused), Part 4 Mid-chassis, Part 5 Baseplate, Part 5F foot element (**pending O39**: O-ring CS 2.0 or 4 rubber feet), test parts: insert coupon, PLA groove coupon. TPU test plate dropped |
| Print projects | First print 2026-10-28 on 3 × H2S (`build_print_projects_v4_3E.py`): A cradle · B Part 5 + diffuser + insert coupon + gauges Ø70.0–71.5 · C Part 4 + sleeve Ø72 + gauges Ø72.0–74.0; spare sleeve-only project. **Results not recorded (O45).** Post-print tests and assembly order: `mechanical/print/TEST_SHEET_v4.3E.md`. Slicer data: `custom_parts_dfm.md` §1.5 |
| Fixings | **M4/M5 in hand (2026-11-03):** M5×10 at the fixed end, M4×10 ×2 at the live end, fitted before the sleeve. The M3-only study (`mechanical/proposals/m3_only_fixings.md`) is history. Still measure the cell threads at B0 |

### 2.3 Electronics
| Item | Value |
|---|---|
| MCU | **ESP32-C3 SuperMini** (headers pre-soldered, ~12 mm tall). *Not* Arduino Nano ESP32. |
| Weighing | VLT-LCS002 1 kg + HX711 module (35 × 22 mm) |
| IMU | MPU-6050 (GY-521), I²C |
| Light | WS2812B 24-LED ring, **ID 71 mm** |
| Power | TW102050 LiPo 1000 mAh (50 × 20 × 10; label: 3.7 V 1000 mAh 3.7 Wh, no charge rating; 3.93 V rest on 2026-11-03) · TP4056 USB-C "4056 V107" with DW01A + FS8205A protection (27.5 × 16.5), **stock 1 A** · Qi 5 V 1 A set (coil ≈Ø40, RX PCB size unknown; Tier 2 only) |
| Power architecture | **Tier 0 = "rev Z", zero purchase:** system runs from TP4056 OUT (no P-FET power path), ring always powered from SYS = VBAT with firmware all-off, VIN_DET divider kept (kit resistors), no ring switch (GPIO21 unconnected but reserved), USB-C charging only. Rev C power path + ring switch stay documented as Tier 2 |
| Tare switch | Kit 12 × 12 mm tactile switch (user 2026-11-03); Part 5 pocket to be enlarged in the next CAD round |
| Soldering capability | Wires soldered directly to module pads/headers: yes. Fine-pitch / 0603 SMD rework: no. Designs must not require it |
| OLED | **Dropped** (2026-10-12) — no exterior surface left |
| Buzzer | **Not allowed** (silent product requirement) |

### 2.4 Budget
₩300,000 cap · DeviceMart order ₩83,916 (incl. dropped OLED ₩10,780) → reserve after order 1 ₩216,084 · M4/M5 screws in hand, ≈₩3,000 (**estimate**, cost not recorded) → reserve ₩213,084 (estimate) · Tier 0 buys no further electrical parts · Tier 2 optional parts ≤ ₩4,400 → worst case ₩208,684 (estimate). Filament from lab stock. Source: `procurement/bom_financial_schedule.md` (`sync_bom.py`, updated 2026-11-03).

### 2.5 Build target: tiers (user, 2026-11-03)
Aim for an easy target first and build on it if time allows. Each tier must keep the next one possible (pins GPIO20/21 reserved, firmware feature flags, CAD parametric). CAD is **not frozen**: the sleeve lock is still being iterated.

| Tier | Content | Target |
|---|---|---|
| **0 (MVP)** | v4.3E base assembled with the real tumbler; battery powered, USB-C charging at 1 A; rev Z power; HX711 weighing with button tare (long press) and progress on the ring (short press); drink/refill events in the serial log; firmware `SMARTBOTTLE_MVF` build (BLE and sleep off, IMU optional; without the IMU a degraded load-cell-only rest gate is used and TC-S02 is not claimed), default hardware rev Z (`-DSMARTBOTTLE_HW_REV_C` = Tier 2). Tests: TC-I01, M01, M06, S01, P01 (USB), P02, U01 | **2026-12-01** |
| 1 | IMU rest gating tuned (TC-S02, K01, E01); BLE events shown in nRF Connect (no custom app); light sleep; daily total in NVS | if time |
| 2 | Qi charging; rev C power path + ring switch (needs FETs/diodes, SOT-23 work) for ≈8-day runtime; custom app | stretch |

Requirements relaxed for Tier 0 (systems to apply): R18 runtime → measure and report, target ≥ 1 day; Qi parts of R11/R17/R20 → Tier 2; drop test (TC-M05 drop) last or omitted; TC-M08 hot fill simplified.

---

## 3. Decision log (append only, newest last)

| Date | Decision | Why |
|---|---|---|
| 2026-10-0x | MCU = ESP32-C3 SuperMini (Option B) | BLE, small, cheap |
| 2026-10-12 | Keep v2 collet/clamp-collar architecture; LED ring on Part 5 under the diffuser | Fits Ø86 |
| 2026-10-12 | Adjustable collet + one fixed TPU liner for Ø70–73 tumblers | One part fits the target tumbler range |
| 2026-10-12 | Cradle/collar in ABS/ASA; base in PLA | PETG not available |
| 2026-10-12 | Bayonet lift-off stop | Load cell in tension when the tumbler is lifted |
| 2026-10-12 | Keep the ordered TW102050 battery; Part 5 → 14 mm | Already ordered |
| 2026-10-12 | Keep ordered 80 mm load cell; M5/M4 fixings | Already ordered |
| 2026-10-12 | Drop the OLED | No exterior surface |
| 2026-10-17 | CAD = SolidWorks via Python; Onshape abandoned | Pipeline in place |
| 2026-10-17 | All project files in English | SKKU course |
| 2026-10-17 | Agent team set up (see `CLAUDE.md`) | Orchestrated work |
| 2026-10-17 | FSM idle mode = light sleep (not deep sleep) | ESP32-C3 deep sleep wipes RAM, which would lose tare and state |
| 2026-10-17 | Pin map rev B (`interfaces.md` §2); no level shifter; ring powered from VBAT | Keeps strapping pins free; 3.3 V logic meets V_IH at VBAT |
| 2026-10-17 | Lift-off (bayonet) gap 0.4 mm (was 1.0) | Protects the load cell in tension, matching the 0.35 mm down stop |
| 2026-10-17 | ERM motor and LDR dropped | Not in kit/order; haptics in a static base adds little; LDR needs a window and sees its own LEDs |
| 2026-10-17 | TP4056 charge current 500 mA (R_PROG 2.4 kΩ) | 1 A = 1C and ~1.3 W of heat next to the load cell |
| 2026-10-17 | Intake accuracy requirement R5 = ±5 mL | Margin over the ±2.1 mL worst-case estimate |
| 2026-10-17 | Button: short press = LED ring shows today's progress (~3 s); long press = tare | OLED gone; ring is the only display |
| 2026-10-17 | Print on lab Bambu Lab single-nozzle printers (enclosed X1E/H2S for ASA); filament from lab stock | Available; every part is single-material, so no multi-material is needed |
| 2026-10-19 | Lab fleet is material-locked (lab notice): **X1C No.03–10 + H2S No.11–13 = PLA only**; **X1C No.01–02 = TPU only**; **H2S No.14 = ASA/ABS only** (single machine). Not X1E. Parts 2/4/5 + coupon → PLA machines; liner + foot ring → No.01–02; cradle + collar → No.14 (one plate). Slicer: OrcaSlicer proposed (polyholes, tolerance test, finer support control), Bambu Studio as fallback. Installed 2026-10-19: OrcaSlicer 2.4.2, Bambu Studio 02.08.02.61, both with X1C + H2S profiles | No.14 is the only ASA machine, so book it early; PrusaSlicer has no Bambu/H2S profiles |
| 2026-10-19 | **CAD v4.2:** the slotted 30 mm TPU liner is replaced by a TPU grip ring (Part 1C, 1.6 × 3.0 section, ID Ø74) in a 0.6 mm groove inside the finger tips, plus a TPU floor tray (new Part 1D, Ø75.8 × 5, 1 mm walls). Proposal: `mechanical/proposals/tpu_liner_redesign.md` | The teacher flagged the liner as unprintable: 12 free-standing 20 × 1 mm flaps, ~3,000 retractions. Ring + tray scored 4.30 vs 2.50 for the current liner |
| 2026-10-19 | v4.2 also fixes two v4.0/v4.1 bugs: the M4 counterbores were cut upward into the band wall (the heads would have stood 4 mm proud); now Ø7.9 × 4.2 downward. O31: the outer M4 head was blocked 0.5 mm by the R38 bore; fixed with an R3.75 vertical scallop. Fit the M4 screws before the tray and ring | Found during the liner study; CAD check with head envelopes: v4.1 had 3 interferences (213.5 mm³), v4.2 has 0 |
| 2026-10-19 | User decisions: **O32** foot ring = grip fit (ID 0.1 mm undersize, glue only as fallback) · **O12** runtime target B = LED-ring power switch (GPIO21), ≈8 days · **O24/O28** block weighing while charging and keep the pre-charge baseline, so a drink taken while charging is still counted · **O9** keep the 0.9 mm skirt ↔ load-cell clearance, feeler-gauge it on the first ASA print · **O26** daily goal 2000 mL default, adjustable from the app over BLE · **O27** midnight reset from BLE time sync, 24 h-after-boot fallback | All the recommended options; closes O9, O12, O24, O26, O27, O28, O32 |
| 2026-10-19 | **O34 BLE radio-on policy approved:** the radio is on only while charging (+120 s after unplugging), for 120 s after boot or a short button press, and while an app is connected (≤5 min on battery). The app syncs on the charger or after a button tap | The core has no automatic light sleep with BLE up; about 0.8 mAh per battery window keeps the ≈8-day target |
| 2026-10-19 | O33 closed: firmware implements the decisions (compiles; not on hardware), foot ring is a 0.05 mm radial grip fit (`FOOT_RING_GRIP`, Part 5F ID Ø75.90), and the systems docs are updated (R17–R19, TC-P03/P04/U02 added) | All 2026-10-19 decisions are now in code, CAD and docs |
| 2026-10-26 | **All printed parts PLA** (user). ASA (H2S No.14) and TPU (X1C No.01–02) dropped. The PLA cradle conditions become hard constraints H1–H4 (`custom_parts_dfm.md`); new R20 (PLA ≤ 50 °C near heat sources) + TC-M08 hot fill. No printing on 2026-10-26: day 1 is bench work with the received parts | Lab/material availability |
| 2026-10-22 | **PLA fallback for Cradle + Collar** (superseded 2026-10-26: PLA is now primary) on H2S No.11–13 if No.14 is unavailable. Allowed only if the tumbler OD ≳ 72 mm (T3), the collar is tightened to snug only, and the T2-PLA finger flex test passes. Hybrid PLA collar + ASA cradle allowed. Conditions: `mechanical/custom_parts_dfm.md` §PLA fallback | ASA was chosen only because PETG was unavailable. PLA finger root ≈52 MPa at full travel vs ≈30–40 MPa interlayer strength (assumed) |
| 2026-10-28 | **Concept E (swappable crush-rib sleeve in a rigid PLA cup) is the cradle for the first print** (user request). Removes the PLA finger-root risk (H3/H4) and the collar/grip ring. Sleeve is sized to the tumbler by gauge rings + one-command rebuild. 3 walls on the cradle accepted to fit the 3 h slot (4 walls = 2 h 48) | All-PLA collet margin poor (≈52 MPa vs 30–40 MPa); 3 h printer slot |
| 2026-11-03 | Remove all Onshape tooling from the project (user); folder cleanup Phase A before sharing the project with the group on GitHub. Phase B (same day, `mechanical/` only, `proposals/` untouched): one `mechanical/archive/`, superseded v4.0/v4.1/v2/v3 CAD + exports archived, slide images → `presentation/cad_infographics/` + `presentation/renders/`; v4.3E (13/13) and v4.2 (15/15) assemblies open with 0 missing references | Onshape was inefficient and unused since 2026-10-17; its keys must never reach a shared repo |
| 2026-11-03 | **Group repository:** git repo in this folder, history database outside OneDrive at `C:\dev\git\SmartBottle.git` (`.git` is a pointer file); to be published as a private GitHub repo. Group members dong-hoon, kyung-won, min-Joo write only in `team/members/<name>/`; `team/shared/` (GOALS, DECISIONS, ALIGNMENT) changes only by PR approved by all; `/team-sync` skill writes the alignment report. Setup guide `team/SETUP.md` | Shared view of everyone's work without editing each other's files; OneDrive can corrupt a `.git` folder |
| 2026-11-03 | **Prototype charges at the stock 1 A (R_PROG 1.2 kΩ kept)** (user); supersedes the 2026-10-17 500 mA decision for the prototype. Conditions: the first charge is supervised with a cell-temperature log and stopped at ≥ 42 °C (R11); charge from USB-C, not Qi, until B8 has run (Qi RX is 5 V 1 A); weighing stays locked while charging (O24/O28). Fallback if a condition fails: limit the input current to 0.5 A (bench supply) or swap R_PROG to 2.4 kΩ. Cell label read 2026-11-03: TW102050 3.7 V 1000 mAh 3.7 Wh, KC mark, no charge-current rating printed; rest voltage 3.93 V | The team cannot rework the 0603-size R_PROG with the lab tools. 1 A = 1C, a common maximum for pouch LiPos (generic, not datasheet); a prototype sees few cycles. Heat ≈ 1.3 W in the TP4056 near PLA and the load cell is handled by the lock and the B8 test |
| 2026-11-15 | **Print the v4.2 finger collet (cradle + collar) on one X1C in a 3 h slot** (user: not happy with the printed v4.3E sleeve holder). Project `mechanical/print/SB_PLA_X1C_cradle_collar.gcode.3mf`, 2 h 37 min 49 s (Orca estimate), 80 g; no CAD change, levers in `custom_parts_dfm.md` §1.3.1. Printed without the groove coupon, so gate H3 is not met beforehand: the first flex test is on the cradle. No grip element exists yet (O39), and the tumbler OD is unmeasured (H1 open). Print result: not recorded yet | The plate was 3 h 32 on the X1C with the H2S settings; 53 min of that was `tree_strong` support under the cradle floor |
| 2026-11-03 | **Tiered build target (§2.5), Tier 0 by 2026-12-01; zero-purchase "rev Z" power architecture; Qi charging moved to Tier 2; no custom app (nRF Connect for Tier 1); MVF firmware build; 12 × 12 kit tare switch; M4/M5 screws in hand (O40 closed: M4/M5); CAD not frozen** (user) | Expert feasibility review 2026-11-03: Qi at 1 A overloads the RX (≈1.1 A) and gives 2.2–3.8 W in the base; power path and ring switch need SOT-23 work and a scope to validate; no app exists; 4 weeks left. Cost of rev Z: runtime ≈1–3 days instead of ≈8 (ring quiescent ≈12–24 mA, assumed) |
| 2026-11-23 | **CAD v4.4 (Part 5 + Part 4; cradle, sleeve and diffuser unchanged from v4.3E)** (user): Part 5 stays 14 mm; **underside non-slip groove removed → stick-on rubber feet (to buy)**; kit 12 × 12 tare switch + round cap (closes O37/C12/E-7); USB-C pocket corners chamfered (wall 0.48 → ≥ 1.6) + lintel over the socket nose (TP4056 goes in nose-first); E-6 1.5 mm stand-off ledges under the TP4056 (vent grille still open); battery pocket shifted 2 mm to −X (X −30…26); wire paths: Part 4 hole A moved to Ø6 (−12, 18) over a new well, hole B Ø8 at (−12.7, −26.4), new IMU hole Ø3.5 (23, −11.35) → Part 5 channel → HX711 pocket, so no wire passes the flexure or live end; ring capacitor pocket in Part 5 under notch D (470 µF Ø6.3 × 11 **assumed**, user decision, verify at fit-up). Print: `mechanical/print/SB_PLA_X1C_part4_part5_v44.gcode.3mf`, 2 h 34, 65.8 g (Orca estimate). Script `build_smartbottle_v4_4.py`; record `v4_design_review.md` §14 | Poul's review of the printed v4.2/v4.3E base: zero-thickness USB-C wall edges, the Part 4 wire hole (−11, 26) lay over solid PLA, no path for the button and IMU wires. Electronics review: I²C over ≈ 100 mm at 400 kHz is OK (≈ 30–50 pF) |
| 2026-11-26 | **Harness (user):** (a) HX711 GND returns up hole B to the S1 splice at the SuperMini, not separately to OUT− (`schematics.md` §3.4). (b) **IMU wires run straight from the GY-521 to the ESP32 on the Part 4 floor, under the load cell**, taped flat; the IMU hole Ø3.5 is no longer used (no CAD change, it may stay open). Hole B drops from 15 to 10 wires. Drawing: `electronics/diagrams/rev_z_harness_plan.svg` | (a) follows the v4.4 hole table; HX711 ≈ 1.5 mA on a short shared return, differential bridge input; B9 decides. (b) shorter I²C run (≈ 40 mm instead of ≈ 100 mm via Part 5), fewer wires in hole B and the trough. This relaxes the v4.4 rule "no wire passes the flexure": floor top Y 16 vs cell underside Y 22 gives 6.0 mm, ≈ 5 mm clear over ≈ 1 mm wire, against ≤ 0.35 mm cell travel to the overload stop. Valid only if the wires are fixed flat to the floor |
| 2026-11-30 | **Battery switch + hole C (user, CAD done by user):** (a) a battery disconnect switch, operable from outside the Part 5 baseplate, is fitted; it replaces "unplug the battery" for flashing (O14) and is the product's off switch. **Position: between the cell + and TP4056 B+** (user, 2026-11-30): OFF = true off (zero drain) and safe flashing; charging only with the switch ON; rating ≥ 1 A DC (`assumed`, check the part); (b) the load-cell cable exits on the opposite side to the schematic assumption, so the 4 load-cell wires (E+, E−, A+, A−) now go through a **new hole C, same size as hole B (Ø8), on the opposite side of the load-cell pedestal**; hole B keeps the HX711 + button wires (6). Hole C at (12.7, −26.4), Ø8 (mirror of B). HX711 turned 180° (analog end +X under hole C, digital end −X under hole B); harness diagram and `schematics.md` §3.7 updated | Load-cell cable exit verified on the part (was an assumption on the drawing); switch gives a safe flash and storage state |
| 2026-11-30 | **VBAT divider = R6 10 kΩ + R7 10 kΩ + C1 100 nF** (user), supersedes 3 + 3 × 10 kΩ; R8–R10 deleted (R11 keeps its name). **VIN_DET = R1, R2 2 × 10 kΩ top / R3–R5 3 × 10 kΩ bottom, k = 0.600** (user), supersedes 1 k + 10 k / 2 × 10 k (k 0.645 reached 3.67 V at 5.5 V with ±5 % resistors, over the 3.6 V abs max); now 2.85–3.30 V nominal, 2.74–3.43 V worst case. Tier 2 Qi must re-check V_IH with this ratio. Both dividers become sealed 3-lead in-line modules, sealed only after the B3 ADC calibration (`schematics.md` §3.7) | Ratio unchanged (÷ 2, firmware unchanged); the battery switch removes the storage-drain argument; 0.2 mA ≈ 0.4 % of run load; lower source impedance; 2 parts instead of 6 |
| 2026-12-07 | **Final cradle = v4.2 finger collet + threaded clamp collar (Part 1 + Part 1B)** (user), as printed on the X1C 2026-11-15; supersedes concept E (v4.3E sleeve) as the cradle. Lower half per v4.4. Grip range ≈Ø70.3–73.6 (design), tightened by the RH P3 collar thread (no twist-lock lugs). Docs still describing v4.3E as current must follow (mechanical, systems: R2/R3/TC-M07). Grip element (O39) status not recorded | User was not happy with the printed v4.3E sleeve holder; final presentation needs one defined design |
| 2026-12-07 | **Grip element = silicone ring on the collet fingers** (user; replaces the proposed NBR O-ring, closes O39 for the grip). **PLA fingers survived use without cracking** (user, qualitative; no measured clamp force or cycle count), so the finger-root stress concern (H3/H4, ≈52 MPa est.) did not show in practice. Silicone ring dimensions/source not recorded. Software (firmware slides) is owned by a teammate, not Poul | Built and used on the final prototype |
| 2026-12-02 | **Ring bulk cap C2 = 220 µF ≥ 6.3 V** (user), supersedes 470 µF; C3 100 nF kept; both from ring VDD (+) to ring GND (−) at the ring pads. Part 5 pocket unchanged (measure the can) | On the LiPo the running sag is set by the battery path (≈ 40 mV at 150 mA); C2 only damps switch-on ringing, which any ≥ 100 µF electrolytic does |
| 2026-12-09 | **No diffuser ring (Part 2) in the finished build** (user). The LED ring sits in the base without it. Section 03 slides updated; the exploded-view videos/renders still show it | Not made |

---

## 4. Known contradictions

The onboarding pass on 2026-10-17 resolved C1–C8: the Onshape, 52 mm, PETG, OLED and buzzer references are gone, the BOM is updated, and the old expert review, `.agents/` and `backup_da/` are deleted. `Masterplan.txt` is historical. Items from the old expert review that are still open were moved to §5.

| # | Where | Issue | Owner |
|---|---|---|---|
| C9 | `procurement/bom_financial_schedule.md` §2.1 | Lists P5 "silicone thermal pad over the Qi coil", but O18 decided no conductive pad; P-FET ×2 + 2N7002 are missing from the BOM | **closed 2026-10-26** |
| C10 | `electronics/bench_test_plan.md` B2.4 / B8 vs R11 / TC-P01 | Cell temperature limit 45 °C vs requirement 42 °C. R11 (42 °C) wins | **closed 2026-10-26** |
| C11 | `interfaces.md` §1 / CAD (HX711 pocket 4 mm) vs O18 guidance (5 mm) | Settle with the measured module height (B0.3) | mechanical + electronics |
| C12 | Tare switch: lab-kit tactile switches are 12 × 12 mm; Part 5 pocket is 8 × 8 × 11.2 | Resolved in CAD v4.4 (2026-11-23): 12 × 12 side-mounted pocket + cap U-slot | **closed 2026-11-23** |
| C13 | `electronics/STATUS.md` still asks for the O12 runtime decision | Decided 2026-10-19 (option B) | **closed 2026-10-26** |

---

## 5. Open issues (cross-domain)

| # | Issue | Owner |
|---|---|---|
| O1 | Qi RX PCB size unknown → needs a pocket | mechanical (after the parts arrive) |
| O2 | HX711 seat: proposed Part 5 pocket 36×23×4 on −Z side — electronics to confirm the 4 mm height incl. wiring | mechanical + electronics |
| O4 | Only one M5 screw holds the load-cell fixed end — check stiffness on the first print | mechanical |
| O5 | AMTEC Spredsert hole size → print a test coupon | mechanical |
| O7 | Monday presentation content | orchestrator |
| O8 | Both stops are unloaded design values. Measure the load cell's deflection at 1 kg (Stage 2), then retune the 0.35/0.4 mm gaps | mechanical + bench |
| O13 | **Tier 2 only (2026-11-03).** Tier 0 uses rev Z (no power path). Rev Z safety: keep the system load ≤ 50 mA while charging (ring off, HX711 powered down) so the TP4056 terminates; flash only with the battery unplugged (O14) | electronics |
| O42 | **Simulation (2026-10-28), not run in ngspice/Wokwi yet:** `electronics/sim/` (SPICE, cross-checked in QSPICE + `run_checks.py`) found (a) slow Qi loss → 3V3 dips to 2.8–2.9 V for 5–8 ms via the Q1 body diode; fix candidate D3 1N5819 across Q1; (b) ring switch-on inrush 9–21 A / 2 µs, SYS droop 0.5–1.0 V; fix candidate soft start (100 kΩ pull-up, 10 kΩ gate R, 4.7 nF C_GD). Also marginal: 3V3 at 2.94 V on a 350 mA radio burst at 3.4 V cell; GPIO20 52 mV under 3.6 V at 5.5 V USB. **Rule:** ring off while VIN_DET HIGH (full white on external power overloads D2/Qi RX). `firmware/sim/` = Wokwi digital sim (`-DSMARTBOTTLE_SIM`). **Decided 2026-11-03:** rev D (D3 + soft start) deferred to Tier 2; not applicable to rev Z | electronics |
| O14 | **Safety:** never connect SuperMini USB and the battery together until the USB/5 V diode is verified (bench step B0.6) | electronics (bench) |
| O16 | HX711 filter + cable rules designed (100 nF across A+/A−, ≤80 mm twisted, clamp ≤10 mm from the fixed end). **v4.4:** 2 × Ø2.2 tie holes in Part 4 at (−10.7, −16/−20) take a micro tie ≤ 2.0 mm, valid only if the cell cable exits near the gauge (Z ≈ −13…−20); if it exits the outer end face (Z ≈ −40) they are ≈ 20 mm too far → move/add a tie hole after seeing the real cable exit at B0 (mechanical, parametric); HX711 analog end (E±/A±) at −X under hole B, digital end at +X (`electronics/schematics.md` §3.7); digital bundle must not run alongside the analog pair (90° crossings OK). Bench check: HX711 noise with I²C running vs idle | electronics (bench step B4) |
| O18 | Thermal (1.3–2.0 W while charging on Qi): **no conductive pad**; ≥3 mm gap between the heat sources and the load cell/HX711; TP4056 at the outer wall with vents; load cell ≥10 mm outside the coil footprint; room for a ~15×20 mm power-path perfboard; HX711 pocket depth 5 mm | mechanical — next CAD round |
| O29 | IMU mounting axis: +Z up assumed in firmware → confirm in CAD Part 4 | mechanical |
| O20 | All-PLA (2026-10-26): confirm PLA filament is supplied by the lab, the booking rules for X1C No.03–10 / H2S No.11–13, and the 0.4 mm nozzle | user |
| O36 | **Superseded by v4.3E:** grip range is set by the sleeve ID, rebuilt per tumbler OD (gauge rings Ø70–74). R2 remains open only if one sleeve must fit several tumblers | closed 2026-10-28 |
| O35 | The BLE library leaks ~0.5 kB per radio window (estimated, ~40 kB per 8-day cycle; a reboot clears it). Measure on the bench before fixing. Also check RING_EN default-off (10 kΩ gate pull-down) and the VIN_DET threshold at bench step B2b | firmware + electronics (bench) |
| O30 | TPU tests T1/T2 no longer apply (all-PLA). Still run: T3 tumbler OD at 25–29 mm, T2-PLA groove coupon + finger flex, O-ring fit trials (O39), T4/T5 on the first PLA cradle | mechanical + user |
| O23 | Onshape removed from the project (2026-11-03): `.mcp/`, `mcp_config.json`, `.env`, `.env.template` in the Recycle Bin; `onshape` entry removed from Antigravity's `~/.gemini/config/mcp_config.json` (backup `mcp_config.backup-20261103-154125.json` there still holds the keys). Still open: **revoke the keys in Onshape**, then delete that backup | user |
| O37 | **Closed 2026-11-23 (CAD v4.4):** kit 12 × 12 switch (body 3.7, pins 2.5, body + cap 11.9, cap flange Ø13) side-mounted at +X; switch + cap drop in from above, LED ring covers the slot. Verify fit and feel on the print | closed |
| O38 | **Closed for Tier 0 (2026-11-03):** M4/M5 in hand; no electrical purchase for Tier 0 (rev Z). P-FET ×2, 2N7002, 1N5819 ×2, SOT-23 adapters, 100 kΩ ×2 are Tier 2 only | systems (BOM) |
| O39 | **Grip closed 2026-12-07: silicone ring fitted on the collet fingers.** Floor tray / feet part still as below. Was: **Decision:** replacements for the TPU parts — grip ring → NBR-70 O-ring in the existing groove (CS from T3), floor tray → same STL in PLA, foot ring → O-ring CS 2.0 or 4 self-adhesive rubber feet ≤ 1.5 mm. O-rings must be bought (`v4_design_review.md` §12.2) | user |
| O40 | **Closed 2026-11-03: M4/M5 in hand and used.** (Was: fix the load cell with M3 (bench/prototype only, degraded) or buy M4×10 ×2 + M5×10 ×1 (recommended for the product). First measure the cell: holes per end, through or blind, thread, pitch.) Still measure the threads at B0 | closed |
| O43 | **1 A charging (2026-11-03):** update the docs that still say 500 mA / 2.4 kΩ (`electronics/schematics.md`, `bench_test_plan.md` B2, `components_datasheets.md`, power budget in `interfaces.md` §3, BOM, the Wiring Manual artifact). Re-check with 1 A: TP4056 dissipation and O18 thermal layout, Qi RX overload when charging on Qi, the COOLDOWN length after charging (120 s may be short), B8 PLA ≤ 50 °C (R20). Review 2026-11-03 found: TP4056 0.8–1.45 W on USB-C (peak at the start of CC); Qi at 1 A overloads the RX (Qi → Tier 2); COOLDOWN → exit on weight stability, max 20 min (assumed); mechanical proposes 1.5 mm stand-offs + a vent next to USB-C. **Docs updated 2026-11-03 in all four domains; firmware part done** (cool-down rule in `cooldown_rule.h`, charging-load rule, `[THERM]` log; MVF/full/SIM compile, 0 warnings). Remaining: measure at B2/B8 (system current while charging ≤ 50 mA, termination, cool-down constants) | electronics, systems, firmware, mechanical |
| O44 | **Wiring fit in the Ø86 × 14 mm base** (expert review 2026-11-03, high risk): SuperMini ≈12 mm tall with headers; no Qi RX / perfboard pocket. Options for the next CAD round: one open electronics bay, Part 5 height 14 → 20 mm (one parameter), connectors (JST) between Part 4 and Part 5. Build the harness on a printed Part 5 first. **v4.4 (2026-11-23):** H 14 kept; every wire now has a path (see decision log); no room for a divider-resistor tray (largest free area ≈ 12 × 5), so the dividers ride in-line in the harness. Still open: fit the real harness on the v4.4 print | mechanical + user |
| O46 | **Tier 0 runtime below target** (electronics 2026-11-03, estimate): MVF build (BLE + sleep off) with the ring always powered draws ≈43–62 mA → ≈14–20 h on 850 mAh, under the ≥ 1-day target. Options: 80 MHz CPU + IMU unpowered (measure at B3), pull light sleep into Tier 0, or accept < 1 day for Tier 0. Decide after the B3 current measurement | user, after bench B3 |
| O45 | **Print-day results 2026-10-28 not recorded** (gauge ratings, gaps, sleeve fit) | user → mechanical |
| O41 | **Concept E selected for the first print (2026-10-28).** Confirm after fit test: pull-out ≥ 20 N (estimate 30–90 N, μ assumed), insertion force acceptable, twist-lock holds. Open item E-3 (detent) in `v4_design_review.md` §13 | mechanical (test), user (confirm) |
