> **ARCHIVED 2026-10-17 — v1-era recipes** (10 mm base, PETG, 52 x 35 LiPo pocket). Superseded by `../scripts/build_smartbottle_v4.py` and `../v4_design_review.md`.

# SolidWorks Parametric Feature Recipes — SmartBottle

This document provides the exact coordinate datums, sketch geometries, and parametric feature sequences for modeling all custom mechanical parts, standard COTS bounding envelopes, and the master assembly in SOLIDWORKS 2025.

All dimensions are in **millimeters (mm)**.

---

## 1. Global Coordinate System Conventions

To ensure zero rebuild errors and seamless assembly mating:
* **Datum Origin $(0, 0, 0)$**: Centered at the geometric center of the circular base on the **Top Plane**.
* **Z-Axis / Y-Axis Alignment**:
  * In SolidWorks default orientation: **Top Plane** has normal $+Y$ (upward).
  * Radial cross-sections are centered at $X = 0, Z = 0$.
  * Cylinder height extrusions extend upward along the $+Y$ axis.
* **Master Envelope**: Outer Diameter $\varnothing 86.0\text{ mm}$, total puck stack height $52.0\text{ mm}$.

---

## 2. Part 5: Baseplate & Power Tray (`SmartBottle_Part5_Baseplate.SLDPRT`)

* **Process**: 3D Printing (PETG), Solid infill on floor.
* **Envelope**: $\varnothing 86.0\text{ mm} \times 10.0\text{ mm}$ Height.

### Feature 1: Base Cylinder (Boss-Extrude)
* **Sketch Plane**: Top Plane
* **Sketch Entities**: Circle centered at $(0.0, 0.0)$, Radius $= 43.0\text{ mm}$ ($\varnothing 86.0\text{ mm}$).
* **Feature**: `solidworks_create_extrusion(depth=10.0, reverse=False)`
* **Top Face Coordinate**: $(0.0, 10.0, 0.0)$
* **Bottom Face Coordinate**: $(0.0, 0.0, 0.0)$

### Feature 2: LiPo Battery Well (Cut-Extrude)
* **Sketch Plane**: Top Face $(0.0, 10.0, 0.0)$
* **Sketch Entities**: Centered Rectangle $52.0\text{ mm} \times 35.0\text{ mm}$:
  * Corner 1: $(-26.0, -17.5)$
  * Corner 2: $(26.0, 17.5)$
* **Feature**: `solidworks_create_cut_extrusion(depth=6.2)` (Leaves $3.8\text{ mm}$ floor).

### Feature 3: TP4056 Charger Module Well (Cut-Extrude)
* **Sketch Plane**: Top Face $(0.0, 10.0, 0.0)$
* **Position**: Offset towards side wall for USB-C cable entry or internal routing:
  * Width: $18.0\text{ mm}$, Length: $22.0\text{ mm}$
  * Center: $(0.0, 24.0)$
  * Corner 1: $(-9.0, 13.0)$
  * Corner 2: $(9.0, 35.0)$
* **Feature**: `solidworks_create_cut_extrusion(depth=4.0)`

### Feature 4: Qi Inductive Receiver Pocket (Cut-Extrude)
* **Sketch Plane**: Bottom Face $(0.0, 0.0, 0.0)$ (facing down towards wireless charger)
* **Sketch Entities**: Circle centered at $(0.0, 0.0)$, Radius $= 24.5\text{ mm}$ ($\varnothing 49.0\text{ mm}$).
* **Feature**: `solidworks_create_cut_extrusion(depth=1.5)`
* **Verification**: Floor thickness directly beneath coil $= 10.0 - 6.2 - 1.5 - \dots \rightarrow$ Floor membrane thickness $= 1.2\text{ mm} \pm 0.1\text{ mm}$.

### Feature 5: Fastening Clearance Holes (3x M3 on PCD Ø79.0mm)
* **Sketch Plane**: Bottom Face $(0.0, 0.0, 0.0)$
* **Hole Pattern**: 3 holes spaced $120^\circ$ apart on Radius $= 39.5\text{ mm}$ ($\varnothing 79.0\text{ mm}$ PCD):
  * Hole 1: $(0.0, 39.5)$
  * Hole 2: $(34.208, -19.75)$
  * Hole 3: $(-34.208, -19.75)$
  * Diameter: $\varnothing 3.4\text{ mm}$ (clearance for M3 screw shank).
* **Feature**: `solidworks_create_cut_extrusion(depth=10.0)` (Through All).
* **Countersink**: $\varnothing 6.5\text{ mm} \times 90^\circ$ countersink on bottom face for flush DIN 7991 M3 screws.

### Feature 6: Underside Non-Slip Friction Ring Groove (Cut-Extrude)
* **Sketch Plane**: Bottom Face $(0.0, 0.0, 0.0)$
* **Sketch Entities**: Concentric Annular Slot:
  * Outer Circle: Radius $= 41.25\text{ mm}$ ($\varnothing 82.5\text{ mm}$)
  * Inner Circle: Radius $= 38.75\text{ mm}$ ($\varnothing 77.5\text{ mm}$)
  * Mean Diameter $= \varnothing 80.0\text{ mm}$, Width $= 2.5\text{ mm}$.
* **Feature**: `solidworks_create_cut_extrusion(depth=1.2)`

---

## 3. Part 4: Mid-Chassis & Electronics Enclosure (`SmartBottle_Part4_MidChassis.SLDPRT`)

* **Process**: 3D Printing (PETG).
* **Envelope**: $\varnothing 86.0\text{ mm} \times 26.0\text{ mm}$ Height.
* **Nominal Wall**: $2.4\text{ mm}$.

### Feature 1: Outer Shell Cylinder
* **Sketch Plane**: Top Plane
* **Sketch Entities**: Circle centered at $(0.0, 0.0)$, Radius $= 43.0\text{ mm}$ ($\varnothing 86.0\text{ mm}$).
* **Feature**: `solidworks_create_extrusion(depth=26.0, reverse=False)`

### Feature 2: Main Internal Electronics Cavity (Cut-Extrude)
* **Sketch Plane**: Top Face $(0.0, 26.0, 0.0)$
* **Sketch Entities**: Circle centered at $(0.0, 0.0)$, Radius $= 40.6\text{ mm}$ ($\varnothing 81.2\text{ mm}$, leaves $2.4\text{ mm}$ outer perimeter wall).
* **Feature**: `solidworks_create_cut_extrusion(depth=23.6)` (leaves $2.4\text{ mm}$ floor at bottom).

### Feature 3: Load Cell Anchor Pedestal (Boss-Extrude)
* **Sketch Plane**: Interior Floor $(0.0, 2.4, 0.0)$
* **Sketch Entities**: Rectangle $18.0\text{ mm} \times 16.0\text{ mm}$ positioned to support fixed end of load cell:
  * Corner 1: $(-9.0, -32.0)$
  * Corner 2: $(9.0, -16.0)$
* **Feature**: `solidworks_create_extrusion(depth=15.0, merge=True)` (Pedestal top at $Y = 17.4\text{ mm}$).

### Feature 4: Load Cell Brass Insert Pilot Holes
* **Sketch Plane**: Top Face of Pedestal $(0.0, 17.4, -24.0)$
* **Hole Pattern**: 2x holes along $Z$-axis spaced at $15.0\text{ mm}$ pitch:
  * Hole 1: $(0.0, -16.5)$
  * Hole 2: $(0.0, -31.5)$
  * Diameter: $\varnothing 4.2\text{ mm}$ (for M3 Spredsert heat-set inserts `[1067969]`).
* **Feature**: `solidworks_create_cut_extrusion(depth=6.0)`

### Feature 5: WS2812B 24-LED Ring Upper Shelf (Cut-Extrude)
* **Sketch Plane**: Top Rim $(0.0, 26.0, 0.0)$
* **Sketch Entities**: Annular shelf:
  * Outer Diameter: $\varnothing 86.0\text{ mm}$ (outer edge)
  * Inner Diameter: $\varnothing 72.0\text{ mm}$ (Radius $= 36.0\text{ mm}$)
* **Feature**: `solidworks_create_cut_extrusion(depth=3.5)` (recess shelf to seat 24-LED ring flush).

### Feature 6: External Side Ports & Windows
* **Tare Pushbutton Port**: Side through-hole $\varnothing 7.2\text{ mm}$ centered at $Y = 12.0\text{ mm}$.
* **0.96" OLED Viewport**: Rectangular cutout $26.0\text{ mm} \times 14.5\text{ mm}$ on Front face.
* **CdS LDR Optical Port**: Radial through-hole $\varnothing 4.2\text{ mm}$ with $0.5\text{ mm} \times 45^\circ$ chamfer.
* **Piezo Buzzer Port**: Radial through-hole $\varnothing 1.5\text{ mm}$.
* **USB-C Port**: Cutout $9.5\text{ mm} \times 3.5\text{ mm}$ on Right face at MCU height.

### Feature 7: Overload Protection Stop Boss
* **Sketch Plane**: Interior Floor $(0.0, 2.4, 0.0)$
* **Location**: Directly beneath live cantilever end of load cell:
  * Size: $14.0\text{ mm} \times 14.0\text{ mm}$ boss
  * Height calibrated to leave nominal gap: $0.35\text{ mm} \pm 0.05\text{ mm}$ under beam at zero load.

---

## 4. Part 2: Radial Light Guide & Prism Ring (`SmartBottle_Part2_DiffuserRing.SLDPRT`)

* **Process**: Optical Clear PMMA / Translucent PETG.
* **Envelope**: $\varnothing 85.8\text{ mm} \text{ OD} \times \varnothing 72.2\text{ mm} \text{ ID} \times 3.0\text{ mm}$ Thickness.

### Feature 1: Annular Ring Extrusion
* **Sketch Plane**: Top Plane
* **Sketch Entities**: Two concentric circles:
  * Outer Circle: Radius $= 42.9\text{ mm}$ ($\varnothing 85.8\text{ mm}$)
  * Inner Circle: Radius $= 36.1\text{ mm}$ ($\varnothing 72.2\text{ mm}$)
* **Feature**: `solidworks_create_extrusion(depth=3.0, reverse=False)`

### Feature 2: 45° TIR Reflection Chamfer
* **Selection**: Top-inner circular edge (Radius $= 36.1\text{ mm}$, $Y = 3.0\text{ mm}$)
* **Feature**: `solidworks_create_chamfer(distance=1.5, angle=45.0)`
* **Function**: Redirects upward vertical LED flux outward radially ($90^\circ$ turn) via Total Internal Reflection.

---

## 5. Part 1: Floating Cradle (`SmartBottle_Part1_Cradle.SLDPRT`)

* **Process**: 3D Printing (PETG).
* **Envelope**: $\varnothing 86.0\text{ mm} \text{ OD} \times 22.0\text{ mm}$ Total Height.

### Feature 1: Base Puck
* **Sketch Plane**: Top Plane
* **Sketch Entities**: Circle centered at $(0.0, 0.0)$, Radius $= 43.0\text{ mm}$ ($\varnothing 86.0\text{ mm}$).
* **Feature**: `solidworks_create_extrusion(depth=22.0, reverse=False)`

### Feature 2: Tumbler Well Recess (Cut-Extrude)
* **Sketch Plane**: Top Face $(0.0, 22.0, 0.0)$
* **Sketch Entities**: Circle centered at $(0.0, 0.0)$, Radius $= 37.0\text{ mm}$ ($\varnothing 74.0\text{ mm}$).
* **Feature**: `solidworks_create_cut_extrusion(depth=16.0)` (Leaves $6.0\text{ mm}$ solid bottom floor).

### Feature 3: Underside Load Cell Cantilever Interface Boss
* **Sketch Plane**: Bottom Face $(0.0, 0.0, 0.0)$
* **Sketch Entities**: Boss $14.0\text{ mm} \times 14.0\text{ mm}$ positioned over live end of load cell:
  * Position: Centered over live tapped holes
* **Feature**: `solidworks_create_extrusion(depth=2.5, reverse=True, merge=True)`

### Feature 4: Underside Fastening Holes (2x M3 @ 15.0mm pitch)
* **Sketch Entities**: 2x clearance holes $\varnothing 3.4\text{ mm}$ spaced $15.0\text{ mm}$ center-to-center.
* **Counterbore**: $\varnothing 6.0\text{ mm} \times 3.0\text{ mm}$ deep from tumbler floor side for M3 socket head cap screws.

### Feature 5: Labyrinth Dust/Fluid Skirt & Air Gap
* **Perimeter Lip**: Downward skirt on outer rim ($\text{OD } 86.0\text{ mm}, \text{ID } 83.0\text{ mm}$), axial drop $4.0\text{ mm}$.
* **Air Gap**: Maintains continuous $1.5\text{ mm}$ radial air gap with Part 4.
* **Lead-in Chamfers**: $1.0\text{ mm} \times 45^\circ$ on lower rims.

### Feature 6: Condensation Drainage Weep Holes
* **Sketch Plane**: Front/Right Planes
* **Entities**: 2x $\varnothing 2.0\text{ mm}$ radial through-holes at lowest perimeter channel to safely eject condensation outward.

---

## 6. Standard COTS Bounding Parts Catalog

To be generated as native `.SLDPRT` files for assembly packaging:
1. `COTS_LoadCell_1kg.SLDPRT`: $47.0 \times 12.0 \times 6.0\text{ mm}$ aluminum bar with $4\times$ M3 holes ($15\text{ mm}$ pitch).
2. `COTS_ESP32_C3_SuperMini.SLDPRT`: $22.5 \times 18.0 \times 4.5\text{ mm}$ PCB + USB-C plug.
3. `COTS_WS2812B_LED_Ring.SLDPRT`: $\text{OD } 86.0\text{ mm}, \text{ID } 72.0\text{ mm} \times 2.8\text{ mm}$.
4. `COTS_TP4056_Module.SLDPRT`: $18.0 \times 22.0 \times 4.0\text{ mm}$.
5. `COTS_LiPo_1000mAh.SLDPRT`: $50.0 \times 20.0 \times 10.0\text{ mm}$ pouch.
6. `COTS_Qi_Receiver_Coil.SLDPRT`: $\varnothing 40.0\text{ mm} \times 1.2\text{ mm}$ disc.
7. `COTS_MPU6050_IMU.SLDPRT`: $21.0 \times 16.0 \times 3.0\text{ mm}$.
8. `COTS_OLED_096in.SLDPRT`: $27.0 \times 27.0 \times 3.5\text{ mm}$.
9. `COTS_ERM_Motor_1027.SLDPRT`: $\varnothing 10.0 \times 2.7\text{ mm}$ cylinder.
10. `COTS_Fastener_M3x12.SLDPRT`: DIN 7991 M3 $\times$ 12mm countersunk screw.
