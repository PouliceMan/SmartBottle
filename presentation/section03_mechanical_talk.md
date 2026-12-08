# Section 03 – Mechanical design & fabrication: slides and talk (Poul)

Final presentation **Wed 2026-12-09 13:30 KST**. The talk is 15 min for the whole team plus 5 min Q&A. **The PPT must be submitted by 13:00.**
Five sections share the 15 min, so section 03 gets **≈ 3 min**. That leaves room for 4 slides at about 45 s each.

## 1. How the rubric is applied to section 03
The iCampus "Final Evaluation" sheet has 5 criteria, each worth 20 points. Section 03 carries most of two of them:

| Criterion | What the judges look for | Where section 03 proves it |
|---|---|---|
| **Design & Planning** | Drawings and plan are logical and systematic. Engineering principles are applied. Material and fabrication method fit the job. | Animated grip (wedge/collet principle) · load-path animation (single load path, overload stop) · exploded architecture · materials & methods table |
| **Fabrication & Implementation** | The build follows the plan. The prototype is high quality and precise. | CAD-to-print numbers (gaps, layer tops on critical faces, print time and mass) · photo of the printed part next to the render |
| Evaluation & Improvement *(touch only)* | Improvement and reflection | One sentence: the v4.3E sleeve was printed, rejected and replaced by the collet. That shows an iteration loop. |

## 2. Slide plan (what to change in the deck)
The 4 animated slides currently sit after p8 under the eyebrow "02 | INSIDE THE PRODUCT", which is the hardware section.

| # | Slide | Graphic | Change |
|---|---|---|---|
| 03-1 | **p12 Final mechanical design** | Video **inside_1_grip** in place of the "[Final CAD render]" placeholder | Keep the 3 cards. Card 1 becomes "Ø70–74 mm collet". For the "[Final change]" lines, write "Replaced the printed v4.3E sleeve holder" on card 1, "Gap set in CAD: 0.35 mm" on card 2 and "0 interferences in the CAD check" on card 3, or delete the lines. |
| 03-2 | **Load path** (moved in_s2) | Video **inside_2_weighing** | Change the eyebrow to "03 \| MECHANICAL DESIGN". |
| 03-3 | **Architecture** (moved in_s3) | Video **inside_3_exploded** | Change the eyebrow to "03 \| MECHANICAL DESIGN". |
| 03-4 | **p13 Materials & methods** | Table (§3) + one photo of the printed cradle/collar | Fill the empty table. |
| — | in_s4 electronics close-up | Video **inside_4_electronics** | Hand it to the hardware presenter: it fits next to p10 (circuit) in section 02. |

The videos autoplay, are muted and blend into the slide background (#f4f8f9).
- **In Present mode** a video starts when its slide opens. Do not click during a clip: a click advances the slide.
- Each clip ends on a 0.4 s hold, so talk over that frame.
- Set slide transitions on the video slides to **None**. The API cannot set this, so do it in the Slides menu.
- The person presenting must be able to open the Drive folder "Mok-m-alarm exploded-view steps". The videos are private Drive files, so a teammate's account cannot play them unless the folder is shared with them.
- **Fallback if the Wi-Fi fails:** `presentation/exploded_view/slide_steps/step1-8.png` (stills) and the MP4s in `presentation/exploded_view/video/`.

## 3. Content for p13 (Materials & methods)
| Part | Material | Method | Why |
|---|---|---|---|
| Upper body (floating cradle, Part 1) | PLA | FDM, Bambu X1C, 0.4 nozzle, 0.2 mm layers, 0.10 mm on the load-cell seat | Stiff enough for a 1 kg load, accurate thread, prints in < 3 h |
| Clamp collar (Part 1B) | PLA | FDM, "precise wall" on the RH P3 thread | Thread and 20° cone must be dimensionally true |
| Collet fingers (12 × 1.8 × 20 mm) | PLA + silicone ring | Printed with the cradle | Fingers flex elastically; silicone adds friction on the tumbler |
| Mid-chassis / baseplate (Parts 4, 5) | PLA | FDM, Part 5 printed upside down without support | Pockets for the electronics are self-supporting |
| Load cell mount and fasteners | Aluminium cell + steel M5 × 10 / M4 × 10 | Bought (COTS) | One fixed end and one live end give a defined cantilever |

## 4. What to say (≈ 3 min)

**03-1 · Grip (≈ 50 s, Design & Planning: principle)**
> "Our product must fit a tumbler the user already owns. Tumblers vary in diameter, so we designed a collet grip for 70 to 74 millimetres.
> Twelve flexible PLA fingers sit inside a collar with a 20-degree internal cone. Screwing the collar down pushes the cone over the fingers. That is the wedge principle: a small turning torque becomes a large radial clamping force. A silicone ring on the fingers adds friction.
> This was not our first design. We first printed a sleeve concept, tested it with the real tumbler, and rejected it. The collet replaced it."

**03-2 · Load path (≈ 45 s, Design & Planning: engineering principle)**
> "The most important mechanical rule in a scale is a single load path. The cradle floats: it touches the rest of the product only through the load cell. So every gram of water goes through the sensor and nothing short-circuits it.
> Under the cradle there is a 0.35 millimetre gap. If someone presses hard on the bottle, the cradle hits the base before the load cell is overloaded. It acts as a mechanical fuse for the sensor."

**03-3 · Architecture (≈ 35 s, Design & Planning: systematic)**
> "Here is the whole stack. There are four printed parts: cradle, collar, mid-chassis and baseplate. The lower half is a static enclosure: logic in the middle, LED ring and battery in the base. Every part was modelled parametrically in SolidWorks. We drove the CAD with Python scripts, so a change to one dimension rebuilt the whole assembly and re-checked it for interference."

**03-4 · Materials & fabrication (≈ 45 s, Fabrication & Implementation: quality, precision)**
> "Everything is printed in PLA on Bambu printers. PLA is stiff, accurate and fast, which suits a prototype. We printed the critical faces precisely: the load-cell seat at 0.1 millimetre layers, and the slicer settings placed a layer top exactly on each critical face.
> The checked assembly has zero interferences and gaps of 0.35 and 0.40 millimetres, as designed. The cradle and collar printed in 2 hours 38 minutes from 80 grams of PLA, and the fingers have survived daily use without cracking."

## 5. Likely questions and short answers
| Question | Answer |
|---|---|
| Why PLA and not PETG/TPU? | Stiffness and accuracy for the thread and load-cell seat. PLA creeps at high temperature, so the product is for room temperature. A next version would test PETG for the fingers. |
| How strong are the fingers? | Estimated root stress ≈ 52 MPa at full clamp, close to the PLA limit. That is why the fingers are 20 mm long. In use, none has cracked. A cycle test was not done. |
| How accurate is the weighing? | Refer to Test 1 (±2 g, section 05). The mechanics only have to make sure all the weight goes through the cell, as shown in the load-path slide. |
| What would you change? | Measure the load cell's real deflection and retune the 0.35 mm stop. Make the clamp quicker to use (a twist-lock instead of a full thread). |
| How long did a print take? | Cradle + collar 2 h 38 min / 80 g. Mid-chassis + baseplate 2 h 34 min / 66 g. |

## 6. Facts to keep consistent (source: `docs/PROJECT_STATE.md`, 2026-12-07)
- **Grip range:** the deck says "70–74 mm", and the design value is Ø70.3–73.6 (PROJECT_STATE). Saying "about 70 to 74" is fine. If someone asks, give 70.3–73.6.
- **Overload gap:** 0.35 mm is the designed and measured-in-CAD value. It has not yet been retuned to the measured cell deflection (open O4), so don't call it "calibrated".
- **Finger stress:** 52 MPa is an estimate, not a measurement.
- **Dimensions:** Ø86 mm, 72 mm tall with the collar clamped.

## 7. Applied to the deck (2026-12-09)
Backup made first: "BACKUP 2026-12-08 – Mok-m-alarm final presentation (before section 03 edits)" (Drive folder "Mok-m-alarm exploded-view steps").
- **Section 03 order:** p12 → load path → architecture → p13.
- **p12:** the grip video replaces the placeholder. Card 1 now reads "Threaded collar clamps 12 fingers." The orange "[Final change]" lines became teal facts.
- **Load-path and architecture slides:**
  - The eyebrow is now "03 | MECHANICAL DESIGN".
  - The new titles are "Load path: all weight goes through the sensor" and "Product architecture: four printed parts".
  - The captions were shortened, because the long versions were cut off.
- **p13:** table filled (§3, condensed).
- **in_s1:** deleted, because its grip video now sits on p12.
- **in_s4 (electronics):** stays before p10 in the hardware part.
- **2026-12-09, later the same day:** the diffuser was not made (user).
  - p12 card 3 now reads "Ø86 × 72 mm package / Electronics fit below the load cell. / 0 interferences in the CAD check."
  - The diffuser row is removed from the p13 table, and the architecture title says "four printed parts".
  - **The videos and stills still show the diffuser ring and its label "Diffuser ring".**
- **2026-12-09 (night):**
  - New slide "How the collet grips the tumbler" after p12 plays the section-cut animation.
  - p12's video was swapped for the corrected clip, where the collar now unscrews counter-clockwise.
  - Section 03 is now p12 → grip section → load path → architecture → p13 (5 slides).
  - Talk line for the new slide: "Two turns of the collar move it 6 mm down. The 20° cone pushes the finger tips 1.9 mm inward until the silicone ring presses on the tumbler wall. A small turning torque becomes a large radial clamp force."
