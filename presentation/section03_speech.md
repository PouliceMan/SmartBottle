# Section 03 – Poul's speech (final presentation, Wed 2026-12-09 13:30 KST)

Matches the deck "Team4 Mok-m-alarm Final Presentation" as read on 2026-12-09:
**p12 → Load path → Architecture → How the collet grips → Materials & methods** (5 slides).
Target **≈ 3 min ≈ 400 words**. Bold = the words to stress. `[pause]` = let the video play.
Background and Q&A answers: `section03_mechanical_talk.md` §5–6.

---

### Hand-over in (from hardware)
> "Thank you. I will now show how the mechanics turn this electronics into a product that holds **your own** tumbler and weighs it correctly."

### 1 · Final mechanical design (p12) · ≈ 35 s
> "Our goal was to work with the bottle the user **already owns**. Tumblers vary in diameter, so the stand needs a grip that adapts.
> Our answer is a **collet**: twelve flexible fingers printed as part of the cradle, and a threaded collar on top.
> You screw the collar down, and the fingers close around the tumbler. To take it out, you unscrew it, like here. `[pause]`
> This was not our first idea. We first printed a fixed sleeve, tested it with the real tumbler, and **rejected** it. The collet replaced it."

### 2 · Load path (in_s2) · ≈ 40 s
> "The most important rule in a scale is a **single load path**.
> The cradle floats. It touches the rest of the product **only through the load cell**. So every gram of water goes through the sensor, and nothing can carry weight past it. `[pause]`
> Under the cradle we left a gap of **0.35 millimetres**. If someone presses hard on the bottle, the cradle lands on the base before the load cell is overloaded. It works as a **mechanical fuse** for the sensor."

### 3 · Product architecture (in_s3) · ≈ 30 s
> "Here is the whole stack: **four printed parts**. Cradle and collar on top, then the load cell. Below it is a static enclosure: the logic boards in the mid-chassis, the LED ring and the battery in the base. `[pause]`
> Every part is modelled **parametrically** in SolidWorks, driven by Python scripts. So when we changed one dimension, the whole assembly rebuilt and was checked again for interference."

### 4 · How the collet grips the tumbler (grip_s) · ≈ 35 s
> "This section cut shows the principle. `[pause]`
> Two turns of the collar move it **6 millimetres** down. The inside of the collar is a **20-degree cone**. It pushes the finger tips about **2 millimetres inward**, until the silicone ring presses on the tumbler wall.
> This is the **wedge principle**: a small turning torque becomes a large radial clamping force. The silicone ring adds friction, so the tumbler does not slip."

### 5 · Materials & methods (p13) · ≈ 40 s
> "Everything is **PLA**, printed with FDM. PLA is stiff and dimensionally accurate, which the thread and the sensor seat need, and it prints fast, which suits a prototype.
> We printed the critical face, the load-cell seat, with **0.1 millimetre** layers. The baseplate is printed **upside down**, so its electronics pockets need no support.
> The load cell and the steel screws are bought parts. One fixed end and one free end give the cell a clean cantilever.
> In CAD the assembly has **zero interferences**. The cradle and collar printed in about **two and a half hours** from 80 grams of PLA."

### Hand-over out (to software)
> "That is the mechanics. *[Name]* will now show the software that turns these grams into reminders."

---

## Delivery notes
- **Don't click while a video runs** – a click goes to the next slide. Talk over the last frame.
- If you run long, cut the parametric-CAD sentence on slide 3 and the cantilever sentence on slide 5 (≈ 20 s).
- Say "about 70 to 74 mm" if asked about the range; the design value is 70.3–73.6 mm.
- Don't call the 0.35 mm gap "calibrated": it is the CAD value, not yet tuned to the measured cell deflection.
