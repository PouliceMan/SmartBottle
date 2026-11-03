> **ARCHIVED 2026-10-17 — obsolete.** Onshape was abandoned; CAD is SolidWorks via Python. All values here (52 mm puck, PETG, 47 mm load cell, 1.5 mm gap) are superseded by `../v4_design_review.md`.

# Onshape CAD Modeling Plan & Master Architecture

This document defines the structured top-down CAD methodology for modeling the SmartBottle assembly in Onshape.

---

## 1. Top-Down Modeling Methodology

To prevent circular references, rebuild errors, and geometric drift, the model is organized into a **Master Skeleton (Layout) Studio** and derived **Part Studios**, followed by a **Top-Level Assembly**:

```
[ Layout / Master Skeleton Studio ]
       │
       ├──(Derive Skeleton Datums & Bounding Sketches)──► [ Part Studio 1: Static Chassis & Base ]
       │                                                    ├── Part 5: Baseplate
       │                                                    └── Part 4: Mid-Chassis
       │
       └──(Derive Skeleton Datums & Bounding Sketches)──► [ Part Studio 2: Floating Cradle & Optics ]
                                                            ├── Part 1: Floating Cradle
                                                            └── Part 2: Light Diffraction Ring
                                                                       │
                                                                       ▼
                                                       [ Top-Level Assembly ]
                                                            ├── Insert Part 1, Part 2, Part 4, Part 5
                                                            └── Import & Mate Standard COTS Models
```

---

## 2. Master Skeleton (Layout) Studio Setup

The Skeleton Studio contains no solid geometry. It contains only primary datum planes, master axes, and master 2D layout sketches defining global design parameters.

### 2.1 Coordinate System & Datums
* **Origin $(0,0,0)$**: Bottom dead center of the assembly (underside of Part 5 Baseplate, resting on the desk).
* **Primary Axis ($Z$-axis)**: Central vertical axis of the cylindrical puck and tumbler.
* **Primary Datum Planes**:
  - `Plane_BaseFloor` ($Z = 0.0\text{ mm}$): Desk contact plane / silicone foot reference.
  - `Plane_QiFloor` ($Z = 1.2\text{ mm}$): Floor of Qi coil pocket.
  - `Plane_BaseSplit` ($Z = 10.0\text{ mm}$): Split interface between Part 5 Baseplate and Part 4 Mid-Chassis.
  - `Plane_LoadCellBaseAnchor` ($Z = 25.0\text{ mm}$): Top surface of Part 4 load cell pedestal.
  - `Plane_LoadCellLiveCradle` ($Z = 31.0\text{ mm}$): Bottom contact face of Part 1 cradle boss.
  - `Plane_CradleWellFloor` ($Z = 36.0\text{ mm}$): Bottom floor of the tumbler well ($3.0\text{ mm}$ cradle floor thickness).
  - `Plane_TopPuckRim` ($Z = 52.0\text{ mm}$): Top upper rim of Part 1 Floating Cradle.

#### 2.2 Master Layout Sketches
* **Sketch_MasterDiameters** (on Top Plane):
  - $\varnothing 86.0\text{ mm}$ Construction Circle: Master outer puck envelope (constant outer diameter across Part 1, 2, 4, 5).
  - $\varnothing 79.0\text{ mm}$ Construction Circle: Part 5/Part 4 bolt circle diameter (BCD) centered within wall perimeter.
  - $\varnothing 74.0\text{ mm}$ Construction Circle: Cradle well ID (providing $+0.5\text{ mm}$ radial slip-fit clearance for tumblers $\le 73.0\text{ mm}$, e.g. Lock&Lock, Starbucks Korea, Stanley).
  - $\varnothing 86.0\text{ mm} / \varnothing 72.0\text{ mm}$ Construction Circles: WS2812B 24-LED ring & Part 2 radial light guide ring envelope.
  - $\varnothing 49.0\text{ mm}$ Construction Circle: Qi coil pocket OD.
* **Sketch_RadialAirGap** (on Top Plane):
  - Inner contour of Part 1 labyrinth lip.
  - Outer mating contour of Part 4 chassis rim.
  - Parametric dimension: Constrained to exactly **$1.50\text{ mm}$** continuous radial offset (upgraded from 1.0 mm) with $1.0\text{ mm} \times 45^\circ$ lead-in chamfers to prevent FDM layer-binding.
* **Sketch_LoadCellEnvelope** (on Front Plane):
  - $47.0\text{ mm} \times 12.0\text{ mm} \times 6.0\text{ mm}$ load cell bounding rectangle.
  - $15.0\text{ mm}$ pitch M3 hole centers at both ends.
  - Upper flexure clearance envelope ($\ge 1.5\text{ mm}$ air gap).
  - Overload Stop Limit Datum: Calibrated nominal clearance gap of **$0.35\text{ mm} \pm 0.05\text{ mm}$** beneath the live cantilever end.

---

## 3. Part Studio 1: Static Chassis & Base (Parts 4 & 5)

In this studio, Part 5 (Baseplate) and Part 4 (Mid-Chassis) are modeled in-context using derived geometry from the Skeleton Studio.

### 3.1 Part 5: Baseplate & Power Tray Modeling Steps
1. **Derive**: Bring in `Plane_BaseFloor`, `Plane_BaseSplit`, and `Sketch_MasterDiameters`.
2. **Main Extrusion**: Extrude $\varnothing 86.0\text{ mm}$ cylinder from $Z=0$ to $Z=10.0\text{ mm}$.
3. **Qi Well Pocket**: Cut pocket $\varnothing 49.0\text{ mm} \times 1.5\text{ mm}$ depth starting from internal floor at $Z=1.2\text{ mm}$ (houses $\varnothing 40\text{ mm}$ Qi receiver coil from kit `[12242275]`).
4. **LiPo Battery Cavity**: Cut rectangular pocket $52.0\text{ mm} \times 35.0\text{ mm} \times 6.2\text{ mm}$ deep (houses 3.7V 1000mAh pouch cell `[1376863]`).
5. **TP4056 Cavity**: Cut rectangular pocket $18.0\text{ mm} \times 22.0\text{ mm} \times 4.0\text{ mm}$ deep.
6. **Screw Clearance Holes**: Add $3\times$ M3 countersunk clearance holes (DIN 7991 / ISO 10642) on $\varnothing 79.0\text{ mm}$ BCD at $120^\circ$ spacing.
7. **Base Non-Slip Ring Groove**: Cut circular annular retention groove on bottom face ($\varnothing 80.0\text{ mm} \text{ mean diameter} \times 2.5\text{ mm} \text{ width} \times 1.2\text{ mm} \text{ depth}$) designed to seat a friction ring (options: 3D-printed TPU ring, standard silicone O-ring, or stamped silicone sheet; specific sealing/foot element deferred to Stage 4 fabrication).

### 3.2 Part 4: Mid-Chassis & Enclosure Modeling Steps
1. **Main Cylinder**: Extrude $\varnothing 86.0\text{ mm}$ cylinder from $Z=10.0\text{ mm}$ to $Z=36.0\text{ mm}$ ($26.0\text{ mm}$ height).
2. **Shell / Core**: Shell body with $2.4\text{ mm}$ nominal wall thickness, open to the top.
3. **Load Cell Pedestal**: Model solid block ($18.0 \times 16.0 \times 15.0\text{ mm}$) terminating at $Z=25.0\text{ mm}$. Add $2\times \varnothing 4.2\text{ mm} \times 6.0\text{ mm}$ holes at $15.0\text{ mm}$ pitch for M3x5mm brass heat-set inserts (`[1067969]`).
4. **LED Shelf (24-LED Ring)**: Extrude circular ring shelf ($\text{OD } 86.0\text{ mm}, \text{ID } 72.0\text{ mm}$, recessed $3.5\text{ mm}$ from upper face, supporting the 24-LED WS2812B ring `[1326932]`).
5. **MCU Bay (ESP32-C3 SuperMini)**: Extrude horizontal retaining snap-rails for $22.5 \times 18.0\text{ mm}$ board `[15193215]`; cut USB-C access port through the side wall.
6. **IMU Boss**: Extrude $21.0 \times 16.0\text{ mm}$ boss with $2\times \varnothing 2.0\text{ mm} \times 3.0\text{ mm}$ height locating pins for MPU-6050 `[1247052]`.
7. **Haptic Pocket**: Cut cylinder $\varnothing 10.2\text{ mm} \times 2.8\text{ mm}$ depth into inner perimeter wall for 1027 ERM coin motor.
8. **Lower M3 Insert Pockets**: Add $3\times$ blind holes $\varnothing 4.2\text{ mm} \times 6.0\text{ mm}$ on $\varnothing 79.0\text{ mm}$ BCD to mate with Part 5 screws using M3x5mm brass inserts (`[1067969]`).
9. **Tare / Mode Button Port**: Cut horizontal through-hole $\varnothing 7.2\text{ mm}$ through outer perimeter wall at $Z=18.0\text{ mm}$ to seat the ergonomic round yellow button cap.
10. **LDR Ambient Light Sensor Window**: Cut $\varnothing 4.2\text{ mm}$ radial light aperture in outer wall to expose the CdS sensor to room lighting.
11. **Buzzer Cavity & Sound Port**: Cut internal cavity $\varnothing 12.2\text{ mm} \times 5.2\text{ mm}$ in electronics floor with a $1.5\text{ mm}$ acoustic pass-through hole.
12. **0.96" OLED Display Bezel**: Cut rectangular viewport $26.0\text{ mm} \times 14.5\text{ mm}$ with internal snap-ribs for SSD1306 display mounting `[1311755]`.
13. **Mechanical Overload Stop Boss**: Extrude solid vertical limit boss directly beneath the live cantilever end of Part 3 / underside of Part 1 boss, dimensioned to maintain an exact calibrated clearance of **$0.35\text{ mm} \pm 0.05\text{ mm}$** under zero load.

---

## 4. Part Studio 2: Floating Cradle & Optics (Parts 1 & 2)

### 4.1 Part 1: Floating Bottle Cradle Modeling Steps
1. **Derive**: Bring in `Plane_CradleWellFloor`, `Plane_TopPuckRim`, and `Sketch_MasterDiameters`.
2. **Main Cylinder**: Extrude $\varnothing 86.0\text{ mm}$ cylinder from $Z=30.0\text{ mm}$ to $Z=52.0\text{ mm}$ ($22.0\text{ mm}$ height).
3. **Tumbler Well**: Revolved cut or pocket: $\varnothing 74.0\text{ mm}$ diameter, $16.0\text{ mm}$ depth, leaving $3.0\text{ mm}$ floor thickness. Add $0.8\text{ mm} \times 45^\circ$ lead-in chamfer at the top entrance.
4. **Load Cell Interface Boss**: On underside, extrude downward boss $14.0\text{ mm} \times 14.0\text{ mm} \times 2.5\text{ mm}$ to $Z=31.0\text{ mm}$. Add $2\times$ M3 counterbored clearance holes (counterbore $\varnothing 6.5\text{ mm} \times 3.5\text{ mm}$ depth, through-hole $\varnothing 3.4\text{ mm}$) at $15.0\text{ mm}$ pitch.
5. **Diffraction Ring Undercut Slot**: Cut annular channel on underside: $\text{ID } 72.0\text{ mm}, \text{OD } 86.0\text{ mm}$, depth $3.2\text{ mm}$.
6. **Labyrinth Skirt**: Extrude downward outer skirt: $1.5\text{ mm}$ wall thickness, $4.0\text{ mm}$ axial drop, ensuring continuous **$1.5\text{ mm}$ radial clearance** to Part 4 with $1.0\text{ mm} \times 45^\circ$ lead-in chamfers.
7. **Condensation Weep Holes**: Cut $2\times \varnothing 2.0\text{ mm}$ radial drainage through-holes at the lowest perimeter channel to safely expel condensation from cold tumblers outward.
8. **Passive Architecture**: Guarantee 100% passive design with zero electronic components or wire routings passing across the live weighing boundary.

### 4.2 Part 2: Radial Light Guide & Diffuser Ring Modeling Steps
1. **Revolve / Extrude**: Extrude annular disc $\varnothing 85.8\text{ mm} \text{ OD} \times \varnothing 72.2\text{ mm} \text{ ID} \times 3.0\text{ mm}$ thickness (flush fit with $\varnothing 86.0\text{ mm}$ puck OD).
2. **Internal Prism Chamfer**: Add $1.5\text{ mm} \times 45^\circ$ internal chamfer on top inner rim to reflect axial upward LED light $90^\circ$ outward radially.
3. **Diffuser Band Recess**: Model $0.2\text{ mm}$ shallow outer recess on the cylindrical vertical face to seat the cut strip of **3M Optical Light Diffuser Film**.
4. **Appearance & Material**: Set material to Translucent Frosted PETG or Clear PMMA.

---

## 5. Top-Level Assembly & COTS Integration

### 5.1 Standard COTS Import
Import STEP models from [`mechanical/cad_models/cots/`](./cad_models/cots/):
1. Load Cell Bar (Part 3) `[15961057]`
2. ESP32-C3 SuperMini (E01) `[15193215]`
3. MPU-6050 GY-521 (S02) `[1247052]`
4. WS2812B 24-Bit Circular RGB LED Ring (A01) `[1326932]` ($\text{OD } 86.0\text{ mm}, \text{ID } 72.0\text{ mm}$)
5. 1027 ERM Motor (A02)
6. Wireless Charging Module (P01) `[12242275]` & TP4056 Module (P02) `[14480641]`
7. 3.7V 1000mAh LiPo Battery (P03) `[1376863]`
8. M3 Fasteners (SUS304 M3x8mm SHCS for load cell, M3x12mm for base from kit `[16034645]`) & M3x5mm brass heat-set inserts `[1067969]`
9. COTS Tumbler (M01, $\le \varnothing 73.0\text{ mm}$)

### 5.2 Assembly Mating Strategy
1. **Ground Base**: Fasten Part 5 (Baseplate) to assembly origin.
2. **Static Stack**: Fasten Part 4 (Mid-Chassis) to Part 5 using $3\times$ Fastened Mates on the M3 $\varnothing 79.0\text{ mm}$ bolt circle.
3. **Electronics & Sub-Assemblies**:
   - Fasten Qi coil, LiPo battery, and TP4056 into their respective Part 5 pockets.
   - Fasten ESP32-C3 SuperMini into Part 4 snap-rails.
   - Fasten MPU-6050 onto Part 4 registration pins.
   - Fasten ERM motor into the press-fit pocket.
   - Fasten WS2812B ring onto the LED shelf.
4. **Load Cell Fixed Anchor**:
   - Fasten Part 3 (fixed base end) to Part 4 pedestal with $2\times$ M3 screws into M3x5mm brass heat-set inserts.
5. **Floating Cradle Assembly**:
   - Fasten Part 2 (Light Ring) into Part 1 annular undercut slot.
   - Fasten Part 1 (Floating Cradle boss) to the live cantilever end of Part 3 using $2\times$ M3 SHCS.
6. **Vessel**:
   - Place COTS Tumbler into Part 1 well using a cylindrical mate with $+0.5\text{ mm}$ radial clearance.

---

## 6. Verification & Interference Analysis

1. **Static Interference Check**: Run Onshape's native Interference Detection tool across the complete assembly. Verify that the only contact points between the floating and static bodies occur through the load cell flexure.
2. **Radial Gap Verification**: Cut section planes along $X-Z$ and $Y-Z$. Measure the circumferential labyrinth gap between Part 1 and Part 4; verify it is uniformly **$1.50\text{ mm} \pm 0.05\text{ mm}$** with $1.0\text{ mm} \times 45^\circ$ chamfers.
3. **Deflection Envelope & Overload Stop Verification**: Verify that under **$0.35\text{ mm}$** downward axial displacement of Part 1 (corresponding to rated $1.2\text{ kg}$ maximum working load), the live cantilever end contacts the Part 4 overload arrest boss, transferring excess force directly into the solid chassis with zero bottoming out or rubbing occurring along the labyrinth skirt.

---

## 7. Automated FeatureScript Generation Workflow

Using the integrated **Onshape FeatureScript MCP Server**, we can automate the creation of:
* The Master Layout Skeleton sketch entities.
* The custom annular Light Diffraction Ring pattern (`concentric_grooves` and `radial_scores`).
* The parametric Labyrinth Seal generator.

When ready to create geometry in Onshape, simply provide the Onshape document URL, and we can invoke FeatureScript tools (`create_feature_studio`, `put_featurescript`, `test_featurescript`) to build these features directly in your workspace.
