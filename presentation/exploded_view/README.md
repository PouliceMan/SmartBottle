# SmartBottle exploded view (poster renders)

Rendered 2026-12-07 from the repo CAD (v4.4 Part 4/5, ring, diffuser) with the **v4.2 finger-collet cradle + clamp collar**, the tumbler lock we are building.

| File | Content |
|---|---|
| `smartbottle_hero_*.png` | Full exploded stack (collar → cradle → load cell → Part 4 → diffuser → LED ring → Part 5) |
| `smartbottle_levels_*.png` | Electronics close-up: Part 4 (ESP32, IMU, dividers) over Part 5 (LiPo, TP4056, HX711, C2, tare) |
| `smartbottle_assembled_*.png` | Assembled with a Ø70–73 mm tumbler |
| `SmartBottle_exploded_view.html` | Interactive three.js page (orbit, explode slider, labels/wires/tumbler toggles). Opens offline except for three.js from jsdelivr. Add `#poster-hero`, `#poster-levels`, `#poster-assembled` (optionally `-nolabels`) for the white poster mode |

`_labels` = with call-outs, `_clean` = no labels. 4800 × 3300 px (≈ 40 × 28 cm at 300 dpi).

## Known simplifications
- Boards (ESP32-C3, TP4056, HX711, GY-521), LiPo, C2, dividers and wires are drawn procedurally to the documented positions in `electronics/schematics.md` §3.7, not from vendor CAD.
- Hole C (Ø8 at (12.7, −26.4)) is not in the repo Part 4 CAD; it is drawn as a dark disc.
- The battery switch is not drawn (position not documented yet).

## Rebuild
`src/sw_export.py` exports STLs from open SolidWorks assemblies; the GLB was built with trimesh. `src/build.py` embeds the GLB + `wires.json` into `template.html`. Headless render: msedge `--headless=new --use-angle=swiftshader --enable-unsafe-swiftshader --window-size=2400,1650 --force-device-scale-factor=2 --virtual-time-budget=40000 --screenshot=out.png "file:///…/SmartBottle_exploded_view.html#poster-hero"`.

## Slide animation (Google Slides, added 2026-12-07)
`video/inside_1_grip.mp4` … `inside_4_electronics.mp4` are the four autoplaying clips on the "What's inside Mok-m-alarm" slides (after "Mok-m-alarm, as built"); `inside_full_film.mp4` is the whole 20.6 s take. 1920 × 796, 30 fps, background #f4f8f9 and Space Grotesk labels to match the deck. Each clip ends on the frame the next one starts on.
The clips in the deck are played from Pouls Drive folder "Mok-m-alarm exploded-view steps"; whoever presents needs view access to it.
`slide_steps/step1–8.png` are matching stills (same camera) if a static version is needed.

Rebuild: `src/template.html` has a scripted timeline (`#anim`: `stackState`, `camKeys`, label fades). `src/capture.sh OUT W H` serves the page with `src/capserver.py`, renders every frame headless (Edge + SwiftShader, canvas fixed at 1920 × 796) and saves JPEGs; `src/cutclips.py OUT clips` cuts them at `CUTS=[0,6.5,10.5,16,20.6]` s and encodes H.264 with ffmpeg. `#step-1` … `#step-8` give the stills.

## Section-cut grip clip and collar direction fix (2026-12-09)
- **`#grip` mode** (`video/inside_grip_section.mp4`, 12.6 s):
  - Shows a half-section (cut plane z = 0) of the cradle, clamp collar, silicone ring and a Ø72 tumbler.
  - The tumbler drops in. The collar then screws down 2 turns **clockwise seen from above** (RH thread, P3 → 6 mm). The fingers tilt inward about their root (y 53 → tip y 72) until the silicone ring meets the tumbler wall.
  - Tip displacement = 0.32 × collar descent. The 0.32 is the CAD cone slope, r 39.8 → 37.4 over y 71 → 78.5, which gives 1.92 mm at 6 mm descent.
  - The silicone ring is drawn as a 0.95 × 2.7 mm band in the groove. Its dimensions are **assumed**, because the real ring was not measured.
- **`#anim` fix:** the film now starts with the collar clamped (6 mm below the CAD "open" position). The collar **unscrews counter-clockwise** (2 turns) before the tumbler is lifted out; it used to turn the tightening way.
  - Only clip 1 and the full film changed.
- **Build:**
  1. Apply `patch_grip.py` to the 2026-12-07 template (already applied in `src/template.html`).
  2. Run `capture.sh OUT 1920 1080 grip`.
  3. Run `encgrip.py OUT clip.mp4`.
- **In the deck:**
  - New slide "How the collet grips the tumbler" (`grip_s`) after p12.
  - p12 now plays `inside_1_grip_v2.mp4`.
