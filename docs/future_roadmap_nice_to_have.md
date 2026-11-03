# SmartBottle: Nice-to-Have & Future Development Roadmap

This document compiles a prioritized backlog of **"Nice-to-Have" features and future development opportunities** for the SmartBottle project.

The backlog is organized into three distinct priority tiers:
1. **Priority 1: Immediate Physical Prototype Extensions** (can be implemented directly using components already available in our 2 SKKU lab kits at ₩0 additional cost).
2. **Priority 2: Intelligent Algorithms & Academic Rigor** (enhances the academic engineering report and evaluation for *EQI2008 Engineering Design*).
3. **Priority 3: Advanced Concepts & Evaluated Ideas** (concepts discussed during architectural ideation, deferred from the MVP to preserve food safety, mechanical simplicity, or power budgets).

---

## Priority 1: Immediate Prototype Extensions (From Lab Kits, ₩0 Extra Cost)

These features incur **₩0 KRW extra cost**, as all required parts are already in our 2 ICBanq / Eduino starter kits.

### 1.1 Physical Tare & Multi-Function Button (Tactile Pushbutton)
* **Kit Component**: 12×12 mm momentary tactile pushbutton with round yellow cap (10 pcs available).
* **Value & Engineering Rationale**:
  * **Quick Manual Tare (Zeroing)**: Although the firmware implements automated software auto-tare, a physical button gives users immediate control to zero the scale when swapping to a different cup, adding ice cubes, or inserting tea leaves.
* **Status**: Promoted to the baseline (decided 2026-10-17): short press = the ring shows today's progress for ~3 s,
  long press = tare. Manual BLE pairing by button is not assigned (a third gesture would be a future option).
* **CAD**: CAD v4 has a 7.2 mm radial port and switch pocket in Part 5.

### 1.2 Automatic Night Mode & Ambient Dimmer (CdS Photoresistor / LDR)
* **Status (2026-10-17): dropped from the baseline.** The LDR needs a window in the shell and would see the
  ring's own light. A time-of-day dimmer in firmware (clock synced from the app) gives the same benefit with no
  hardware. Kept below as a record of the evaluated idea.
* **Kit Component**: 5 mm Cadmium Sulfide (CdS) photoconductive cell (6 pcs available).
* **Value & Engineering Rationale**:
  * The WS2812B LED ring delivers high luminous output to ensure visibility under bright daylight. However, when placed on a bedside table in a dark bedroom, sudden full-brightness hydration reminders would disrupt sleep.
  * The CdS sensor measures ambient lux levels. In dark environments ($< 20\text{ lux}$), LED brightness automatically throttles down to 5–10% (or turns off completely).
* **Mechanical Integration**: A small $\varnothing 4.2\text{ mm}$ radial aperture with a $45^\circ$ light-gathering lead-in chamfer in Part 4.

### 1.3 Audio feedback (passive piezo buzzer) — rejected
* **Status**: Not allowed. SmartBottle is a silent product (`docs/PROJECT_STATE.md` §2.3); no buzzer is fitted
  and GPIO2 is free. Kept here only as a record of the evaluated idea.

---

## Priority 2: Intelligent Algorithms & Testing Tools

### 2.1 Environmentally Adaptive Hydration Algorithm (DHT-11 Temp/Humidity)
* **Kit Component**: DHT-11 Digital Temperature & Relative Humidity Sensor (2 pcs available).
* **Academic Value in Engineering Design**:
  * Most commercial hydration vessels rely on static daily volume targets (e.g., 2,000 mL). In physiological reality, human hydration demands vary significantly with ambient temperature and dry air (notably during dry Korean winters with indoor *ondol* floor heating or hot summers with heavy air conditioning).
  * We can formulate a dynamic environmental compensation model in firmware:
    $$\text{Target}_{\text{adjusted}} = \text{Target}_{\text{baseline}} \times \left(1 + \alpha \cdot (T - 22^\circ\text{C}) + \beta \cdot (50\% - \text{RH})\right)$$
  * Temperature and humidity would be shown in the BLE app (the OLED was dropped on 2026-10-12).

### 2.2 External Live Calibration & Telemetry Monitor (1602 I2C LCD)
* **Kit Component**: 1602 Alphanumeric LCD display with I2C backpack (2 pcs available).
* **Laboratory & Presentation Purpose**:
  * Placed on the benchtop connected in parallel to the ESP32 I2C bus during testing (not built into the puck).
  * Displays raw 24-bit ADC counts, calibrated tare offsets, IMU tilt angles, and BLE transmission status in large, easily readable characters.
  * **Ideal for Academic Demonstrations**: Enables professors and examiners to observe real-time sensor streams without opening a laptop terminal.

### 2.3 MagSafe-Style Magnetic Alignment for Wireless Qi Dock
* **Historical Context**:
  * Base magnets were rejected for the vessel's internal base (Part 5) because permanent neodymium magnets cause variable vertical magnetic pull on steel desk frames (creating $50\text{–}200\text{ g}$ false tare errors).
* **Future Extension**:
  * Wireless inductive charging requires precise axial alignment between TX and RX coils within $\pm 3\text{ mm}$.
  * A weak magnetic guidance ring embedded in an external **desk coaster / charging dock** (rather than inside the mobile bottle puck) can ensure the bottle effortlessly snaps into optimal charging alignment without corrupting the load cell during weighing.

---

## Priority 3: Advanced Concepts & Previously Evaluated Ideas

These concepts were explored during early ideation phases and cataloged for future generations:

### 3.1 Multi-User Identification via RFID / Student ID (RFID-RC522)
* **Kit Component**: MFRC522 13.56 MHz RFID reader + white card + blue key fob (2 sets available).
* **Concept**:
  * If the base is deployed as a stationary "Smart Coaster" in a shared university lab or co-working space, a student taps their SKKU student ID card to register the station. The base retrieves their personal hydration goal and logs consumption to their cloud profile.
* **Why Deferred**: The module PCB footprint ($60 \times 40\text{ mm}$) exceeds the volumetric constraints of an integrated portable bottle puck.

### 3.2 Secondary Liquid Level Sensing (Capacitive Strip vs. Lid Optical ToF)
* **Historical Context**:
  * Alternative liquid level methods evaluated included:
    1. *Capacitive copper tape strips* along the glass exterior.
    2. *Optical Time-of-Flight (ToF) laser rangefinders* mounted inside the lid pointing down at the water meniscus.
* **Why Load Cell Base Weighing Was Selected**:
  * **Food Safety & Hygiene**: An optical ToF sensor in the lid is exposed to hot steam, condensation, and splashing, causing optical fogging and cleaning hazards.
  * **Wiring Complexity**: Lid sensors require wires or spring-loaded pogo-pin contacts running the full height of the tumbler.
  * **Vessel Versatility**: Capacitive strips fail on double-walled insulated stainless steel tumblers.
* **Future Potential (Sensor Fusion)**:
  * In a Version 2.0 system, a non-contact optical lid sensor could serve as a cross-validation check (sensor fusion) to verify load cell delta calculations during drinking events.

### 3.3 Flexible COB LED Strip vs. WS2812B Circular Ring
* **Historical Context**:
  * A continuous flexible COB LED strip wrapped along the perimeter was evaluated for a perfectly seamless illuminated band.
* **Why WS2812B Was Selected**:
  * Most commercial COB strips are single-color (monochrome) or require 12V/24V power rails. Additionally, solder pads on dense COB strips are rigid and prone to fatigue when bent along tight radii.
  * The user explicitly confirmed: *"we don't need the COB"*.
* **Current Solution**:
  * The WS2812B 24-LED RGB ring combined with a 3D-printed internal prism ring (Part 2) and **3M optical light diffuser film (3M 광확산 필름)** achieves a 360° continuous neon halo with individual pixel addressing running on 3.7V/5V.

### 3.4 Motorized Sanitary Lid / Drinking Gate (SG90 Servo / Stepper)
* **Kit Component**: SG90 9g micro-servo (2 pcs) and 28BYJ-48 stepper motor (2 pcs).
* **Concept**:
  * A motorized lid mechanism that automatically opens a spout as an active reminder or acts as an gamified intake lock.
* **Why Deferred**: Introduces significant mechanical complexity, high current consumption ($\approx 500\text{ mA}$ during servo motion), and moving mechanical wear components into a food-contact zone.

### 3.5 Water Quality & Temperature Probing (TDS & Thermistor)
* **Concept**:
  * Probing fluid purity (Total Dissolved Solids — TDS) or fluid temperature to warn users if tea is scalding or water is stale.
* **Why Deferred**: Requires physical metallic probe immersion into drinking water, conflicting with our cardinal rule of **strict food safety isolation** (zero electronic fluid contact).

### 3.6 Full Mobile Application (Flutter / React Native) & Cloud Sync
* **Concept**:
  * A cross-platform mobile application communicating via BLE to log hydration history, sync with **Apple Health** and **Google Fit**, and enable social leaderboards among SKKU classmates.
* **Current Status**: For the initial hardware demonstration, the LED ring and serial/BLE telemetry fulfil the core requirements (the OLED was dropped on 2026-10-12); a full mobile app represents the primary software milestone for Phase 2.

---

## 4. Summary & Action Plan for "Nice-to-Have" Backlog

| Feature / Concept | Primary Hardware Source | Implementation Effort | Recommended Milestone |
| :--- | :--- | :---: | :---: |
| **Button: short = progress, long = tare** | Lab Kit (10 pcs in stock) | Minimal (1 GPIO; port already in Part 5) | **Baseline (in CAD v4)** |
| **Night dimming** | None (firmware clock from the app; LDR dropped 2026-10-17) | Low (firmware only) | **Firmware tuning (LED pattern polish)** |
| **DHT-11 Weather Adaptive Model** | Lab Kit (2 pcs in stock) | Moderate (1 GPIO + academic model derivation) | **During engineering report writing** |
| **1602 LCD Bench Monitor** | Lab Kit (2 pcs in stock) | Low (Parallel connection to I2C bus) | **During laboratory sensor calibration** |
| **MagSafe Dock Alignment** | COTS / External Magnet Ring | Moderate (Requires separate dock chassis) | **Phase 2 (Charging station iteration)** |
| **Mobile App (Apple Health Sync)** | Cross-Platform Software Dev | High (UI/UX + BLE protocol design) | **Phase 2 (Software focus)** |
| **Motorized Lid / TDS / ToF** | Evaluated Early Concepts | Very High (Hygiene & mechanical wear risks) | **Deferred to future generations** |
