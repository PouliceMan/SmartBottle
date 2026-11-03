# Feasibility Study: Custom PCB for SmartBottle (EQI2008)

**Author:** electronics-expert & systems-expert  
**Date:** 2026-11-03  
**Status:** Proposal / Review  
**Target:** SmartBottle Base Electronics (CAD v4.2 / v4.3E Baseline)  

---

## 1. Executive Summary & Verdict

| Question | Assessment | Summary |
|---|---|---|
| **Is it feasible?** | **YES (Highly Feasible)** | Highly feasible if executed as a **Module Carrier / Interconnect PCB** (Architecture A). Bare 2-layer FR4 manufacturing takes 24–48 hours, with 3–4 day express delivery to SKKU Suwon campus. |
| **What does it replace?** | **The "Rat's Nest" & Fragile Perfboards** | Replaces 25+ flying point-to-point jumper wires, loose breadboard wiring, the unmodeled 15×20 mm SOT-23 dead-bug perfboard (O18), manual TP4056 SMD resistor rework, and the mismatched 12×12 mm button (C12/O37). |
| **How much would it cost?** | **₩35,000 – ₩75,000 KRW** | ~16% to 35% of the remaining unallocated project reserve (**₩210,084 KRW** available). Total budget cap is ₩300,000 KRW. |
| **Would it make sense?** | **YES, with huge engineering & grading benefits** | It eliminates the single greatest mechanical and electrical failure mode: **load-cell shunting by stiff wires** and **microvolt analog noise** from the 110–205 kHz Qi field. Crucially, for an SKKU *Engineering Design* capstone project, a custom PCB elevates the project from a "hobbyist breadboard hack" to a "commercial-grade mechatronic device". |
| **Architectural Warning** | **AVOID Monolithic Bare-Chip Board** | Do **NOT** design a ground-up bare-silicon board (bare ESP32-C3 QFN, bare HX711 SOP-16, onboard USB-C). At this point in the semester (November 3), RF layout tuning, impedance matching, and silicon debugging pose unacceptable schedule risks. Use the **Module Carrier Board** approach. |

---

## 2. Current Architecture vs. What a Custom PCB Replaces

### 2.1 The Current Physical Baseline (The Problem)

Under the current baseline (`electronics/schematics.md` rev C, `docs/interfaces.md`, and `mechanical/v4_design_review.md`), the electronics subsystem is distributed across two separate 3D-printed PLA levels and interconnected by manual wiring:

```
┌─────────────────────────────────────────────────────────────┐
│                      PART 4 (MID-CHASSIS)                   │
│  • ESP32-C3 SuperMini module (headers soldered, ~12 mm tall)│
│  • MPU-6050 GY-521 IMU module                               │
│  • Load Cell Fixed End (M5) & Live End (M4)                 │
└──────────────┬───────────────────────────────┬──────────────┘
               │ 25+ Loose Flying Jumper Wires │
               │ (Risk of touching Part 1!)    │
┌──────────────┴───────────────────────────────┴──────────────┐
│                      PART 5 (BASEPLATE)                     │
│  • TW102050 LiPo Battery (50 × 20 × 10 mm)                  │
│  • TP4056 USB-C Charger Module (27.5 × 16.5 mm)             │
│  • HX711 24-bit ADC Breakout Module (35 × 22 mm)            │
│  • Qi Wireless RX Coil (Ø40 mm) + Qi RX PCB                 │
│  • WS2812B 24-LED Ring (OD 86 mm, ID 71 mm)                 │
│  • Tactile Tare Switch (Kit 12×12 mm vs CAD 8×8 mm mismatch)│
│  • Perfboard Power Path (Q1, Q2, Q3, D1, D2, D3, 7+ R, Caps)│
└─────────────────────────────────────────────────────────────┘
```

### 2.2 Itemized List of What a Custom PCB Replaces

| Current Sub-Assembly | Current Physical Implementation | Replaced by Custom Carrier PCB With |
|---|---|---|
| **Inter-Chassis Wiring** | 25+ individual 26–28 AWG flying Dupont/silicone wires through Part 4/5 pass-through holes. | Solid, etched copper traces on an FR4 PCB. Zero loose wires between logic boards. |
| **Power-Path Load Sharing (O13)** | Loose SOT-23 P-FET (Q1 AO3401A) + Schottky diodes (D1, D2, candidate D3 1N5819) on a 15×20 mm perfboard or dead-bug wired. | SMT pads for AO3401A (SOT-23) and SS14/1N5819 (SOD-123/SMA) natively routed on the PCB. |
| **LED Ring Power Switch (O12 Option B / O42)** | P-FET Q2 (AO3401A) + N-FET Q3 (2N7002) + soft-start network (100 kΩ, 10 kΩ, 4.7 nF Miller cap) floating on perfboard. | Integrated SMT switch circuit with dedicated copper pour for heat dissipation. |
| **Voltage Dividers & Decoupling** | Hand-soldered through-hole resistors (100k/100k for SYS, 11k/20k for VIN_DET) and floating 470 µF electrolytic bulk capacitor. | Compact 0805 SMD resistors and dedicated footprint for low-profile 470 µF capacitor (radial or SMD aluminum/tantalum polymer). |
| **Tare / Progress Switch (C12 / O37)** | Lab-kit 12 × 12 mm tactile switch that **does not fit** the Part 5 8 × 8 × 11.2 mm CAD pocket. | Standard 6 × 6 mm right-angle or side-actuated SMD tactile button soldered directly onto the PCB edge, aligning with the Part 5 Ø7.2 mm radial port. |
| **TP4056 R_PROG Resistor Swap** | High-risk manual desoldering of an 0603 SMD resistor ("122") on the COTS module to change charging to 500 mA (bench step B2). | Either an external parallel resistor across PROG pads or native integration of the 2.4 kΩ setpoint resistor. |
| **Star-Grounding (Schematics §3.4)** | Fragile bundle of ground leads soldered to the TP4056 OUT− pad (analog GND, digital GND, power GND). | Continuous low-impedance GND copper plane with isolated AGND/DGND star-point split and ferrite bead (P2). |
| **Load-Cell Analog Front-End (O16)** | Flying wires from load cell to HX711, floating 100 nF differential capacitor soldered across input pins. | Dedicated 4-pin screw terminal or 2.54/1.25 mm latching header with 100 nF C0G capacitor placed 2 mm from ADC inputs. |

---

## 3. Two Architectural Options: Carrier Board vs. Monolithic

### Option A: The "Module Carrier / Motherboard" PCB (Recommended)

In this approach, the PCB acts as an interconnect and power-distribution backbone. The pre-purchased, functional modules are mounted directly onto the PCB (either via pin headers or soldered down flat via castellated / through-hole pads).

```
┌────────────────────────────────────────────────────────────────────────┐
│                   OPTION A: CARRIER MOTHERBOARD PCB                    │
│                                                                        │
│   ┌──────────────────┐   ┌─────────────────┐   ┌───────────────────┐   │
│   │ ESP32-C3 SuperMini│   │  HX711 Breakout │   │   GY-521 Breakout │   │
│   │  (Solder Header) │   │  (Solder Header)│   │   (Solder Header) │   │
│   └────────┬─────────┘   └────────┬────────┘   └─────────┬─────────┘   │
│            │                      │                      │             │
│   ═════════╧══════════════════════╧══════════════════════╧══════════   │
│                 SOLID 2-LAYER FR4 CARRIER PCB (WITH GND PLANE)         │
│   ═════════╤══════════════════════╤══════════════════════╤══════════   │
│            │                      │                      │             │
│   ┌────────┴─────────┐   ┌────────┴────────┐   ┌─────────┴─────────┐   │
│   │ Onboard SMT      │   │ Integrated SMT  │   │ SMT 6x6mm Button, │   │
│   │ Power-Path (Q1)  │   │ Ring Switch (Q2)│   │ Connectors, Caps  │   │
│   └──────────────────┘   └─────────────────┘   └───────────────────┘   │
└────────────────────────────────────────────────────────────────────────┘
```

- **What stays as modules:** ESP32-C3 SuperMini, HX711 module, GY-521 IMU, TP4056 USB-C module (or TP4056 integrated).
- **What is integrated on the PCB:** All discrete transistors (Q1, Q2, Q3), Schottky diodes (D1, D2, D3), soft-start RC networks, voltage dividers, filtering capacitors, the 6×6 mm tactile button, and keyed terminal pads for battery, Qi coil, load cell, and LED ring.
- **Complexity:** Low to moderate (2 layers, standard 6/6 mil trace/space, no controlled impedance RF routing).
- **Design Time:** 1 to 2 days in KiCad.
- **Risk:** Very low. Even if a trace is wrong, standard bodge wires can fix it.

### Option B: The "Fully Integrated Monolithic" PCB (NOT Recommended)

In this approach, all breakout boards are discarded and bare ICs are placed on a single PCB:
- Bare ESP32-C3FN4 (QFN-32) + 40 MHz crystal + matching network + PCB trace antenna.
- Bare HX711 IC (SOP-16).
- Bare MPU-6050 / ICM-42670 IC (QFN-24).
- Bare TP4056 + DW01A + FS8205A battery protection ICs + USB-C receptacle.

**Why Option B is a dangerous trap for Fall 2026:**
1. **RF Antenna Risk:** Designing a 2.4 GHz BLE antenna with 50 Ω impedance on a custom stackup without a vector network analyzer (VNA) risks severe radio range degradation.
2. **QFN Solderability:** MPU-6050 and ESP32-C3 are fine-pitch QFN packages with central thermal ground pads. They require solder paste stencils, a reflow hot plate/oven, and microscope inspection. Hand rework in a student lab is difficult.
3. **Boot Strapping Traps:** ESP32-C3 requires precise pull-up/pull-down states on GPIO2, GPIO8, and GPIO9 during power-on reset. Any minor schematic oversight bricks the MCU.
4. **Time Window:** As of 2026-11-03, only 5–6 weeks remain in the SKKU semester. A respin of a failed monolithic board would guarantee missing the final project presentation.

---

## 4. Pros and Cons Analysis (Architecture A - Carrier PCB)

### Pros

1. **Elimination of Mechanical Load Shunting (Critical for R5 Accuracy):**
   - In `docs/system_specification.md` and `mechanical/v4_design_review.md` §3, the primary mechanical requirement is that **Part 1 (cradle) must float completely on the load cell**.
   - With 25+ hand-soldered wires running inside an Ø86 mm base, stiff wires or loose loops will rub against Part 1's skirt or the live-end screws. Under a side touch or temperature change, wire friction causes 5–50 g of hysteresis/shunting.
   - A rigid carrier PCB completely confines wiring to the stationary chassis (Part 4/5), ensuring **zero mechanical contact** with the floating cradle.

2. **Analog Signal Integrity (Reaching R5 = ±5 mL Target):**
   - The load cell sensitivity is ~1.0 mV/V. At 3.2 V excitation, full-scale 1000 g output is 3.2 mV.
   - Therefore, **1 gram of water = 3.2 µV**. The system requirement R5 (±5 mL) corresponds to a signal of **only 16 µV**.
   - The Qi receiver operates at **110–205 kHz**, radiating magnetic flux directly beneath the electronics.
   - Flying breadboard wires create large magnetic loop areas that pick up induction spikes. A PCB allows:
     - Continuous solid ground plane acting as an eddy-current shield.
     - Symmetrical differential trace routing for A+ and A−.
     - Direct placement of the 100 nF C0G differential filter capacitor 2 mm from the HX711 pins (as specified in `electronics/schematics.md` §3.7).

3. **Solves the Button Mismatch (Issue C12 / O37):**
   - The lab kit only has a 12 × 12 mm tactile switch. Part 5 has an 8 × 8 × 11.2 mm pocket for a 6 × 6 mm tall-plunger button.
   - A custom PCB allows mounting an industry-standard 6 × 6 mm right-angle SMD tactile switch (e.g. Omron B3F series or standard 6×6×X tactile) directly on the edge of the board, protruding cleanly through the Part 5 Ø7.2 mm port. No 3D-CAD redesign of Part 5 required.

4. **Thermal Dissipation & PLA Protection (Requirement R20):**
   - Charging on Qi produces **1.3–2.0 W of heat** inside the base (`schematics.md` §3.8). PLA softens at Tg ≈ 55–60 °C (R20 sets a strict 50 °C limit).
   - On perfboard, the TP4056 and Schottky diodes have negligible thermal dissipation area.
   - A PCB with copper thermal relief planes spreads heat evenly over a larger surface area, preventing localized hot spots that could warp the PLA baseplate or conduct heat into the load-cell fixed end.

5. **Academic & Professional Impact (EQI2008 Grading):**
   - In an SKKU Engineering Design course, a prototype containing a custom-designed PCB scores significantly higher in design maturity, DFM (Design for Manufacturing), and system completeness than a breadboard/perfboard prototype held together with hot glue and electrical tape.

### Cons & Trade-Offs

1. **Lead Time & Turnaround (3 to 6 Calendar Days):**
   - Designing, manufacturing, and shipping a custom PCB takes time. However, express shipping from Shenzhen/HK to Incheon/Suwon via DHL/FedEx takes only 3 business days.
2. **CAD Synchronization:**
   - Instead of 4 separate tiny pockets (TP4056 pocket, HX711 pocket, tactile switch pocket, perfboard gap), Part 5 needs a single clean cavity or mounting ledge. (This is actually a simplification in CAD, but requires one update pass).
3. **Design Effort:**
   - Requires schematic capture and PCB layout in KiCad (estimated 6–10 hours of focused engineering).
4. **Cost:**
   - Requires spending between ₩35,000 and ₩75,000 KRW from the remaining contingency reserve.

---

## 5. Financial Feasibility & Detailed Cost Breakdown

### 5.1 Financial Status in `procurement/bom_financial_schedule.md`

| Item | Amount (KRW) | Status |
|---|---:|---|
| **Course Budget Cap** | **₩300,000** | SKKU course limit |
| Order 1 (DeviceMart) | ₩83,916 | Received 2026-10-26 |
| Planned v4 extras (M4/M5 screws, shipping) | ₩6,000 | Estimated |
| **Current Remaining Unallocated Reserve** | **₩210,084** | Available cash buffer |

### 5.2 Custom PCB Cost Options

#### Option 1: JLCPCB Bare 2-Layer PCB (5 copies) + SKKU Lab Assembly
*Best balance of cost, speed, and learning.*

| Item | USD | KRW (approx. 1:1380) |
|---|---:|---:|
| 5 pcs 2-layer FR-4 PCB (≤ 100 × 100 mm, LeadFree HASL/ENIG) | $2.00 | ₩2,760 |
| DHL Express / FedEx Priority to Suwon, South Korea (3 days) | $21.00 | ₩28,980 |
| Discrete SMT semiconductors & passives (AO3401A, 2N7002, 1N5819, 0805 R/C) from DeviceMart / Eleparts / Lab bins | — | ₩5,000 |
| **Total Spend** | **~$24.60** | **~₩36,740** |
| **Remaining Reserve After PCB** | | **₩173,344** (82.5% intact) |

#### Option 2: JLCPCB SMT Assembly (PCBA - Pre-Assembled Passives & FETs)
*Maximum convenience: Board arrives with all SMT resistors, caps, FETs, and diodes already machine-soldered.*

| Item | USD | KRW |
|---|---:|---:|
| 5 pcs 2-layer PCB | $2.00 | ₩2,760 |
| SMT Assembly Setup Fee + Stencil | $9.50 | ₩13,110 |
| Component Sourcing (Basic + Extended library parts) | $12.00 | ₩16,560 |
| Assembly Labor (2–5 boards) | $4.00 | ₩5,520 |
| DHL Express Shipping to South Korea | $22.00 | ₩30,360 |
| **Total Spend** | **~$49.50** | **~₩68,310** |
| **Remaining Reserve After PCBA** | | **₩141,774** (67.5% intact) |

#### Option 3: Domestic Korean Quick-Turn Fab (SamplePCB / PCBBank)
*Fastest domestic delivery without customs clearance.*

| Item | KRW |
|---|---:|
| 2-layer Quick-turn prototype (2–3 business days) | ₩55,000 – ₩70,000 |
| Domestic CJ / Post courier | ₩3,500 |
| Lab assembly | ₩5,000 |
| **Total Spend** | **~₩63,500 – ₩78,500** |
| **Remaining Reserve** | **~₩131,584** (62.6% intact) |

### 5.3 Financial Conclusion
Financially, ordering a custom PCB is **completely feasible and exceptionally safe**. Even the turnkey assembled PCBA (Option 2) consumes less than one-third of the remaining reserve, leaving over ₩140,000 KRW for any unexpected mechanical or lab expenses.

---

## 6. Mechanical Fit & Integration in CAD v4.2 / v4.3E

### 6.1 Available Physical Envelope in Part 5 (Baseplate)

- **Outer Diameter:** Ø86 mm.
- **Diffuser / Spigot ID:** Part 4 spigot is Ø70 mm, passing through the WS2812B ring (ID 71 mm).
- **Available Height in Part 5:** Y = 0 to 14 mm (14 mm total height).
- **Internal Features:**
  - Central TW102050 LiPo pocket: 56 × 22 × 10.5 mm.
  - Underside Qi recess: Ø49 × 1.5 mm.
  - Peripheral clearance: An annular / horseshoe region around the central battery pocket provides approximately **1,200 to 1,800 mm² of PCB real estate**.

### 6.2 Recommended Form Factor: The "Horseshoe" Baseboard

Instead of having 3 separate rectangular pockets cut into the PLA floor:
1. Shape the PCB as a **C-shaped / horseshoe board** (outer diameter Ø82 mm, inner rectangular cutout 58 × 24 mm to clear the central battery).
2. The board sits flat on the floor of Part 5 (Y ≈ 2 mm, resting above the 1.5 mm Qi recess).
3. The TP4056 module can sit directly at the +Z position so its USB-C port lines up with the existing 9.5 × 4 mm window.
4. The 6 × 6 mm tactile switch mounts at +X, perfectly aligned with the Ø7.2 mm button hole.
5. The HX711 module sits at −Z, immediately adjacent to where the load-cell cable enters.
6. The SuperMini can either plug into female header sockets on this board, or mount in Part 4 and connect via a single keyed 6-pin ribbon/FPC cable.

```
                           +Z (USB-C Port)
                        ┌──────────────────┐
                        │  TP4056 Breakout │
                        └─────────┬────────┘
                   ┌──────────────┴──────────────┐
                   │   Power-Path FETs & Diodes  │
                   │                             │
    -X             │      ┌───────────────┐      │             +X
 ┌──────────────┐  │      │   TW102050    │      │  ┌───────────────────────┐
 │ HX711 Module │  │      │     LiPo      │      │  │ 6x6mm Tactile Switch  │
 │ (Analog ADC) │  │      │ 50x20x10 mm   │      │  │ (Aligned with Button) │
 └──────────────┘  │      └───────────────┘      │  └───────────────────────┘
                   │                             │
                   │  Star GND / Filter Caps     │
                   └──────────────┬──────────────┘
                        ┌─────────┴────────┐
                        │ Load-Cell Term.  │
                        └──────────────────┘
                           -Z (Load Cell)
```

### 6.3 Impact on 3D Printing (CAD Simplification)
- **Eliminates Thin-Wall Violations (N2):** Currently, Part 5 has thin walls (e.g. 1.2 mm wall between M3 hole and HX711 pocket, violating the 1.6 mm FDM rule). Consolidating the floor into a single flat pocket eliminates these fragile internal dividers.
- **Reduces Print Time & Bridging:** The printer no longer has to execute complex retractions and internal overhangs for 4 isolated pockets.

---

## 7. Risk Analysis & Mitigation Strategy

| Risk | Probability | Severity | Mitigation Strategy |
|---|---|---|---|
| **Custom PCB delayed in shipping** | Low | High | **Parallel Bench Path:** Execute Stage 2 bench testing on breadboard as planned. The breadboard serves as the functional proof of concept; the PCB is introduced as the final integration step. |
| **Schematic / Pinout Error on PCB** | Medium | Medium | Include test points, 0 Ω link resistors on critical lines, and 2.54 mm breakout holes for all SuperMini GPIOs. If a trace is incorrect, cut and bodge wire. |
| **SMD Soldering Difficulty in Lab** | Low | Medium | Use standard **0805** passive footprints (easy to hand solder with iron and tweezers) and SOT-23/SOD-123 for transistors/diodes. Avoid 0402 or QFN packages on the carrier board. |
| **CAD Envelope Interference** | Low | Medium | Export the KiCad 3D board model as a STEP file and import it directly into SolidWorks assembly (`build_smartbottle_v4_3E.py`) for automated interference checking before ordering. |

---

## 8. Actionable Recommendation & Step-by-Step Schedule

### Recommendation: **PROCEED with Architecture A (Module Carrier PCB)**

### Step-by-Step Execution Plan

1. **Days 1–2 (2026-11-03 → 2026-11-04): Complete Bench Tests B0–B2 on Breadboard**
   - Confirm R_PROG charge current (500 mA).
   - Test power-path handover (Q1 switchover dip and candidate D3 Schottky).
   - Verify ring soft-start RC values (100 kΩ + 4.7 nF).
   - *Outcome: Circuit schematic and component values are 100% frozen.*

2. **Day 3 (2026-11-05): KiCad Schematic & Layout**
   - Capture the verified `schematics.md` rev C/D circuit in KiCad.
   - Outline the board to fit Part 5 (horseshoe layout, Ø82 mm OD, central battery opening).
   - Place 6×6 mm tactile switch at the exact radial distance of Part 5's button tunnel.
   - Export 3D STEP file and run SolidWorks clash detection against Part 5.

3. **Day 4 (2026-11-06): Order PCB via JLCPCB**
   - Select 2-layer FR-4, 1.6 mm thickness, Black/Green solder mask.
   - Select DHL Express / FedEx shipping to SKKU Suwon Campus.
   - Total cost: ~$25–$30 USD (~₩35,000–₩42,000 KRW).

4. **Days 5–8 (2026-11-07 → 2026-11-10): Fabrication & Parallel Tasks**
   - While PCB is in fabrication and transit, execute 3D printing of mechanical parts (Part 4, Part 5, Cradle v4.3E).
   - Finalize and test firmware state machine on the breadboard prototype.

5. **Day 9 (2026-11-11): Arrival, Assembly & Verification**
   - Solder SMT passives, FETs, and female pin headers.
   - Plug in SuperMini, HX711, GY-521, and TP4056.
   - Install assembly into 3D-printed Part 5 with zero loose wires.
