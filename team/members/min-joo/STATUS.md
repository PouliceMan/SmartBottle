# STATUS — min-joo

**Last updated:** 2026-11-04 (KST)

Keep this file short (≤ 40 lines) and current: delete lines that are no longer true.
Date every bullet (`MM-DD`). `/team-sync` reads exactly these headings, so do not rename them.

## Doing now
- 11-04 Load cell (1 kg bar + HX711) calibration analysis → [loadcell-calibration-2026-11-04/](loadcell-calibration-2026-11-04/)

## Done since last sync
- 11-04 Measured raw HX711 values for a water bottle (177.25 g) at 0, 200–1000 mL and an iPhone 16 Pro
- 11-04 Analysis: noise is small (~0.1–0.5 g), but response is strongly nonlinear and only ~68 % of spec sensitivity (1,464 vs ~2,147 counts/g); 900/1000 mL trials exceeded the 1 kg rating; iPhone trial saturated the ADC

## Blocked by / need from others
<!-- who you wait for and what, e.g. "11-04 need HX711 pocket depth from Poul (mechanical)" -->
- 

## Next (≤ 1 week)
- 11-04 Weigh the top plate; rebuild the mount; recalibrate with known weights 0–800 g (3+ repeats each)
- 11-04 Update firmware to use `tare()` + `set_scale()` and output grams

## Proposals for the group
<!-- ideas or changes you want the team to decide on; link a file in your folder if it is long -->
- 11-04 Use a 5 kg load cell if the bottle (≈ 1.2 kg full) must be weighed, or cap the total load at ~800–900 g with the 1 kg cell

## Requirements I cover
<!-- requirement ids from team/shared/GOALS.md (R1, R5, …) you work on or verify -->
-
