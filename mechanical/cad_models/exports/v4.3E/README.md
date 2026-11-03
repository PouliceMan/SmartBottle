# exports/v4.3E — concept E (current CAD)

This folder holds **only the parts that are new in v4.3E**, written by `scripts/build_smartbottle_v4_3E.py`:

| File | Part |
|---|---|
| `SmartBottle_v4.3E_Part1_Cradle.STEP/.STL` | Part 1 rigid cup cradle (bore Ø79, wall 3.5) |
| `SmartBottle_v4.3E_Sleeve_D<D×10>.STEP/.STL` | Crush-rib sleeve for tumbler OD D (default D720 = Ø72.0, *assumed*); rebuild with `--tumbler-od <D>` |
| `SmartBottle_v4.3E_Gauge_D700 … D740.STEP/.STL` | Sizing-gauge rings Ø70.0–74.0 in 0.5 steps |
| `SmartBottle_v4.3E_Master_Assembly.STEP` | Full assembly (all parts incl. COTS envelopes) |
| `build_log.txt`, `inspection/` | Console log of every build step (interference check, gaps) and PNG views/sections |

**Parts 2, 4 and 5 are unchanged from v4.2 — take them from `../v4.2/`:**
`SmartBottle_v4.2_Part4_MidChassis`, `SmartBottle_v4.2_Part5_Baseplate`, `SmartBottle_v3.0_Part2_DiffuserRing`
(and the insert coupon `SmartBottle_v4.2_TestCoupon_Inserts`). `scripts/build_print_projects_v4_3E.py` reads them from there.
Do not use the v4.2 cradle, collar (1B), grip ring (1C) or floor tray (1D) with v4.3E.
