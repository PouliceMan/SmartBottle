# Test & assembly sheet: v4.3E concept E (PLA)

Replaces the archived operator sheet `archive/print/TODAY_2026-10-28.md` for everything after printing. Print data: `custom_parts_dfm.md`
§1.5. Design values: `v4_design_review.md` §13. **Fill in the result column and give the sheet to the mechanical expert** (results of
2026-10-28 are not recorded yet, O45).

Tools: feeler gauges (0.05–1.0), calipers, sandpaper (240/400) on glass, 3 mm and 4 mm hex keys (the 3 mm key arm must be ≥ 40 mm long),
2 L water bottle + cord/bag, 50 mL water, tissue, thermometer with a probe (K-type on a multimeter, *assumed* available in the lab).

## 1. Assembly order (Tier 0)

Do T5 (§5) **before** the electronics go in. Screws: **M5 × 10** at the fixed end, **M4 × 10 ×2** at the live end (in hand since 2026-11-03).

1. Part 4: press the 4 Spredserts into the pilots chosen on the insert coupon (O5).
2. Load cell fixed end on the Part 4 pedestal: **M5 × 10 from below** (Ø10 counterbore). The M5-thread end sits on the pedestal (−Z), the M4-thread end is the live end (+Z, over the overload pad).
3. Lap the cradle boss (§3 row G1), then fit the cradle: bayonet keys in at −12°, turn +12° to lock.
4. **Live-end M4 × 10 ×2 from the cup floor, sleeve out.** Hex key straight down the Ø79 bore. Snug only (PLA counterbore).
5. Sleeve: lugs into the 2 entry slots, push down, turn **CCW ≈ 20°** (seen from above) to the stop.
6. Electronics into Part 5 (wires soldered directly to the boards; load-cell cable clipped ≤ 10 mm from the fixed end, slack loop,
   nothing may touch the cradle, skirt or live end). TP4056 PCB lifted off the pocket floor (E-6 interim, `custom_parts_dfm.md` Part 5).
7. Part 5 → Part 4: **4 × M3 × 16** from the underside. Check no wire is pinched and the cradle still floats (§3 row G5).
8. Tumbler into the sleeve.

## 2. T3: tumbler size with the gauge rings

Slide each ring over the tumbler base, **notched side first**, to 17–25 mm above the base. Notches: 0 = D70.0, 1 = D70.5 … 8 = D74.0.

| Ring D | 70.0 | 70.5 | 71.0 | 71.5 | 72.0 | 72.5 | 73.0 | 73.5 | 74.0 |
|---|---|---|---|---|---|---|---|---|---|
| Rating (falls on / light drag / firm push / won't go on) | | | | | | | | | |

**Sleeve D = the largest ring that needs a firm push** (if it only drags lightly: D − 0.25). Calipers instead: OD at 17–25 mm.
Claude rebuilds `--tumbler-od <D>` (≈ 3.5 min) → print `SB_PLA_H2S_sleeve_D<D×10>.gcode.3mf` (≈ 49 min). Chosen D: ______

## 3. Gaps (feeler gauges, cradle assembled on Part 4 + cell, no tumbler)

| # | Gap | Design | Pass | Measured | Fix if out |
|---|---|---|---|---|---|
| G1 | Boss underside after lapping | flat | no ridges; sand only until the marks are gone | | — |
| G2 | Cell underside ↔ Part 4 overload pad | **0.35** | 0.30–0.40 | | too big: tape shim on the pad (≈ 0.05–0.1 per layer); too small: sand the pad |
| G3 | Bayonet key top ↔ keyway ceiling (lift-off) | **0.40** | 0.35–0.45 | | tape on the key top / sand the key top |
| G4 | Key bottom ↔ keyway floor; cradle floor ↔ Part 4 rim | **1.0 / 1.0** | ≥ 0.6 | | sand |
| G5 | Skirt ↔ Part 4 OD; relief channel ↔ cell corner (O9) | 1.0 / **≥ 0.9** | nothing touches all round | | centre the cradle before tightening the M4 |

## 4. T4: grip of the sleeve on the tumbler

| Step | Pass | Result |
|---|---|---|
| Push the tumbler in by hand (expected ≈ 65–130 N, a firm push) | goes in by hand, no cracks/whitening at the ribs | |
| Hang a **2 L water bottle** (≈ 2.0 kg × 9.81 ≈ **20 N**) from the base with a cord/bag, lift by the tumbler only, hold 10 s | base does not slip off | |
| Twist the tumbler CCW and CW by hand | CCW holds; note if CW unlocks the sleeve (E-3 detent) | |
| **Repeat the hang after 1 week** (PLA creep) — date: ______ | still holds | |

Too hard to insert → rebuild with `--interference 0.15`. Slips → next D down or `--interference 0.35`.

## 5. T5: drips (before the electronics are fitted)

Tumbler in, base assembled without electronics. Pour **50 mL** of water slowly down the outside of the tumbler and over the rim.
Wait 5 min, take the cradle off, wipe Part 4 and Part 5 with tissue.

| Pass | Result |
|---|---|
| Part 4 top and Part 5 pockets dry; water only in the sleeve floor or off the outer drip land | |

Water at the M4 heads → silicone dab on the heads (E-4).

## 6. B8 temperatures at 1 A (with electronics, USB-C only, supervised)

Charge from USB-C at 1 A, base fully assembled, tumbler in, room temperature noted. Read every 5 min until charge end.
**Stop at once if the cell reaches ≥ 42 °C (R11).** The cell rested at 3.93 V (2026-11-03): dissipation is then ≈ 1.1 W; the worst
case (≈ 2 W) is only reached from ≈ 3.0 V, so note the start voltage.

| Probe point | Limit | Max reading |
|---|---|---|
| P1 TP4056 IC top (reference) | — | |
| P2 PLA pocket floor next to the PCB | **≤ 50 °C (R20)** | |
| P3 Part 4 floor underside above the module | **≤ 50 °C (R20)** | |
| P4 Load cell live end | note (drift) | |
| P5 Battery surface | **< 42 °C (R11)** | |
| Ambient / start voltage | — | |

P2 or P3 > 50 °C → vent/stand-offs (E-6) before the next charge, or the 0.5 A fallback. Also note how long P4 takes to return to
within 1 °C of ambient after unplugging (firmware COOLDOWN length).
