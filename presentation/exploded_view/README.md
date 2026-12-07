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
