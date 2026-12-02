# Printed PLA tumbler (fits the v4.3E sleeve D72.0)

Made 2026-11-23 so the cradle can be tested without buying the COTS tumbler, and to serve as a known-tare test mass.

| File | OD in the grip zone (17–29 mm above the base) | Use |
|---|---|---|
| `SB_PLA_tumbler_D720.stl` | 72.00 mm | Nominal for the printed `SB_PLA_H2S_sleeve_D720` (0.25 mm rib interference) |
| `SB_PLA_tumbler_D718.stl` | 71.80 mm | Spare if the D720 is too tight (FDM outer walls usually print +0.1–0.2 mm oversize, *assumed*) |

Geometry: wall 2.4 mm, floor 3.0 mm, straight to z = 34 mm, then flares to OD +8 mm at the 130 mm rim (≈2.3°), half-round rim, 0.8 mm base chamfer, R4 inner floor fillet. About 490 mL to the brim, ≈83 cm³ PLA (≈100 g).
Rebuild: `python make_tumbler.py --od <D>` (trimesh; checks the mesh is watertight and reports the grip OD from a section at z = 23 mm).

**Print:** 0.2 mm layers, **6 walls** (the wall is solid, so it holds water), 6 bottom and 5 top layers, no supports, no brim needed. PrusaSlicer CLI check passed for both; it estimates ≈7 h at Prusa default speeds. Bambu speeds will be faster (not checked).

**Limits:** PLA softens around 55–60 °C (Tg, *assumed* typical value), so use it for cold or room-temperature water only, with no dishwasher. FDM layer lines trap bacteria, so it is not food-safe for long-term use. Rinse it and let it dry.
