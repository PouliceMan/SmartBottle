# Load Cell Calibration Test (2026-11-04)

Calibration test of the SmartBottle weighing setup using a water bottle filled to different levels.

## Setup

| Item | Part |
|---|---|
| Load cell | 4-wire bar load cell, 1 kg rated (DeviceMart VLT-LCS002) |
| ADC | HX711 24-bit load cell amplifier module (DeviceMart SZH-SSBH-016) |
| MCU | Arduino Uno (DOUT = D3, SCK = D2) |
| Firmware | `scale.read_average(10)` raw value printed every 500 ms, no tare / scale factor |

Test objects:

- iPhone 16 Pro (column A)
- Water bottle, empty mass **177.25 g**, filled to 1000 → 900 → … → 200 mL, then empty (0 mL). There is no 100 mL trial.
- Water levels were set **by eye** using the bottle markings, so the actual volume can differ from the nominal value.

Raw data: [`loadcell_raw_measurements.csv`](loadcell_raw_measurements.csv), converted from the original Excel log ("Raw value: …" lines → numbers). Each column is one trial recorded as **empty (before) → bottle on (plateau) → empty (after)**.

## Method

- **Zero** = mean of the "before" readings and the "after" readings, averaged together.
- **Net** = plateau mean − zero. Samples taken while the bottle was being placed or removed are excluded.
- **Error bar** = √(plateau SD² + (|before − after| / 2)²). This combines the noise during the plateau with the zero drift.
- **Mass** = 177.25 g + water volume, assuming 1 mL ≈ 1 g.
- **Expected sensitivity from the specs:** 1.0 mV/V (typical for a 1 kg bar cell) × gain 128 × 2²³ / 0.5 ≈ **2,147 counts/g**. This is independent of the supply voltage.

Reproduce with (writes the figures as PNG; the committed copies are compressed to WebP):

```bash
python analysis.py loadcell_raw_measurements.csv
```

## Results

| Trial | Mass (g) | Zero | Plateau | Plateau SD | **Net** | Error |
|---|---:|---:|---:|---:|---:|---:|
| iPhone 16 Pro | ~199 | 886,569 | 8,363,547 | 13,927 | *saturated* | — |
| 1000 mL | 1177.25 | 987,618 | 2,225,897 | 166 | 1,238,279 | 20,793 |
| 900 mL | 1077.25 | 945,986 | 2,078,606 | 314 | 1,132,620 | 503 |
| 800 mL | 977.25 | 949,545 | 1,886,469 | 238 | 936,925 | 2,998 |
| 700 mL | 877.25 | 948,467 | 1,690,315 | 215 | 741,848 | 2,972 |
| 600 mL | 777.25 | 947,855 | 1,506,975 | 662 | 559,120 | 2,034 |
| 500 mL | 677.25 | 946,021 | 1,411,411 | 317 | 465,390 | 321 |
| 400 mL | 577.25 | 947,889 | 1,300,088 | 370 | 352,199 | 1,760 |
| 300 mL | 477.25 | 949,455 | 1,138,548 | 671 | 189,094 | 1,104 |
| 200 mL | 377.25 | 950,326 | 1,062,130 | 489 | 111,805 | 4,413 |
| 0 mL (bottle only) | 177.25 | 949,270 | 983,971 | 1,158 | 34,701 | 3,489 |

![Calibration vs spec](calibration_vs_spec.webp)

A second figure, `timeseries_zero_plateau.png` (each trial's raw readings with the zero and plateau windows marked), is produced by running `analysis.py`.

## Insights

1. **We loaded past the 1 kg rating.** The 900 mL trial is 1,077 g and the 1000 mL trial is 1,177 g, about 108 % and 118 % of rated load, and the plate weight adds to that. Cheap 1 kg cells usually tolerate about 120–150 % before permanent damage. The 1000 mL trial was also the first one, right after the iPhone, so if the cell was damaged it could affect every later trial.

2. **Sensitivity is far below spec and increases with load.**

   | Where | Sensitivity | Share of spec (~2,147 counts/g) |
   |---|---:|---:|
   | Linear fit over the water points | 1,464 counts/g | about 68 % |
   | Empty bottle (exact 177.25 g) | about 196 counts/g | about 9 % |
   | 1000 mL trial | about 1,052 counts/g | about 49 % |
   | Steepest 100 mL steps (700 → 900 mL) | about 1,950 counts/g | close to spec |

   A healthy cell should follow the green spec line from zero, with only about 0.05 % nonlinearity. Ours only comes close to spec under heavy load.

3. **Eyeballed water levels can't explain the problem.** The water points fit a straight line well (R² = 0.988). The line puts the actual fills within about −53 to +42 mL of nominal, which is plausible for filling by eye. But that line crosses zero at about 340 g and predicts −242k counts for the empty bottle, while we measured +35k. The empty bottle's mass is exact, so this gap is real nonlinearity in the sensor.

4. **Likely cause: mechanical load path or overload, not electronics.** Noise is small: the plateau SD is about 0.1–0.5 g and the zero drift is about 0–2 g. Low sensitivity at light loads usually means part of the weight bypasses the cell. Common reasons:
   - the plate or the cell touching the base or frame
   - no spacers, so the cell can't flex freely
   - stiff wires or a screw carrying part of the load
   - a cell that is already strained or damaged from overload

5. **The zero reading is very high.** The empty-scale reading is about 950k counts, which is about 0.44 mV/V or roughly 440 g equivalent; a typical spec allows only ±0.1 mV/V. Possible reasons:
   - a heavy top plate
   - the mounting bending the cell before anything is placed on it
   - permanent deformation from overload

6. **The iPhone trial is invalid.** The plateau of about 8.36 M counts is right at the HX711's 24-bit maximum (8,388,607), so the ADC was saturated. A ~199 g phone should add only about 430k counts. After the phone was removed, the zero also dropped by about 130k and took time to recover. This points to a large force (pressing on the phone or levering the bar) or electrical interference, not the phone's weight.

## Next steps

- [ ] Weigh the top plate. Keep plate + bottle + water ≤ about 800–900 g, or switch to a 5 kg load cell to measure 1 L of water.
- [ ] Rebuild the mount as a proper single-point beam: one end bolted to the base, the other to the plate, with spacers so only the middle bending section flexes.
- [ ] Recalibrate with known weights from 0 to about 800 g, each weighed on a kitchen scale, and repeat each 3 times or more. Check that the slope is close to 2,000 counts/g and that the empty-bottle point falls on the same line as the others.
- [ ] Retest the iPhone gently, placed at the center with no hand contact.
- [ ] Update the firmware to use `tare()` and `set_scale()` so it outputs grams directly.

> Note: the load cell numbers above are typical values for 1 kg bar load cells (e.g. 1.0 ± 0.1 mV/V, 0.05 % FS nonlinearity). Please check them against the VLT-LCS002 product page.
