# Systems Expert — STATUS (2026-11-03)

## Current state
- **Build target:** Tier 0 prototype by **2026-12-01** (PROJECT_STATE §2.5). The course final demo/report date
  is **unknown**. The roadmap is now a 4-week plan (W1–W4) with Tier 1/2 as "if time".
- **1 A charging, USB-C only, rev Z power** applied to the spec (§1, R11, R14, R17, R20, §3.1, §4), the matrix
  (TC-P01 stop rule at ≥ 42 °C + zero-recovery log, TC-P02 ≤ 1.1 A), math §4 (charger heat, cool-down), README.
- **Requirements carry a Tier column** (R1–R20). Relaxed: R18 = measure/report, ≥ 1 day (≤ 41.7 mA mean);
  Qi parts of R11/R17/R20 → Tier 2; R2 = real tumbler in its sleeve; R7 drop last/optional; R20 hot fill
  simplified (30 min, sleeve surface); R3 height = CAD height ± 0.5 (v4.3E 72.0).
- **Every test case has a Tier.** Tier 0 set: TC-I01, M01, M06, S01, P01 (USB-C), P02, U01 (a–c). Collet/TPU
  leftovers removed from TC-M05/M07/M08/K01/I01 and spec §3/§3.1.
- **Budget (`sync_bom.py`, run 2026-11-03):** Order 1 ₩83,916 → reserve ₩216,084 (recorded spend only).
  M4/M5 in hand, cost not recorded, ₩3,000 estimate carried → ₩213,084. Tier 2 optional parts ≤ ₩4,400
  (P6 2.4 kΩ removed) → ₩208,684 worst case. xlsx sheets: `Extras_In_Hand`, `Tier2_Optional_Parts` (old
  `Planned_v4_Purchases` / `Lab_Bin_First_Parts` deleted by the script). Kit 12 × 12 switch = "USED IN PRODUCT".
- `tests/systems_calcs.py` passes (2026-11-03). It now also covers charger heat (1.45 → 0.80 W at 1 A) and R18 limits.
- Error budget unchanged: worst case ±2.09 mL (42 % of R5), RSS 2σ ±1.19 mL; all inputs *assumed*.
- No test case has a recorded result yet.

## Open tasks
- Add the course final demo/report date as soon as the user has it; re-plan Tier 1 against it.
- Record results in the matrix the same day they are run (W1: TC-P02, TC-P01 run 1).
- After TC-P01 run 2: set the cool-down text (R17, math §4) from the measured zero-recovery time.
- After the W2 CAD round (O44): update R3 if Part 5 grows; update spec §3 parts rows.
- Agree the TC-P04 use profile with firmware (*assumed*). R15 thresholds: retune after TC-U01.
- Replace *assumed* values (HX711 noise, slosh ζ, non-linearity, thermal drift, PLA temperatures) in math §2.4/§5
  and `tests/systems_calcs.py` after the bench.
- If a screw receipt appears: replace the ₩3,000 estimate in `sync_bom.py` and rerun.
- `future_roadmap_nice_to_have.md` not reviewed against the tiers.

## Hard-won facts / gotchas
- The IMU sits on the static base: it sees lift, set-down and tilt but **not slosh**. The load-cell variance gate
  (σ_LC ≤ 0.30 g) makes readings slosh-safe.
- Slosh f₁₁ ≈ 3.6–3.8 Hz; decay to 5 % takes 2.6–13 s, so a fixed 1.5 s wait is not enough.
- Tilt error mostly cancels in an intake difference: 0.69 g uncompensated at 3°.
- Charging: weighing blocked, **baseline not replaced**; first valid reading after the cool-down is
  classified against the pre-charge baseline.
- At 1 A the 5 V 1 A Qi RX would need ≈1.1 A: that is why Qi is Tier 2. A laptop USB port may not give 1 A; the
  tests specify a ≥ 5 V 2 A charger.
- R_PROG is never desoldered (no 0603 rework); TC-P02 does not measure it out of circuit.
- v4.3E exports only the new parts (cradle cup, sleeve, gauges); Parts 2/4/5 and the insert coupon come from
  `exports/v4.2/`.
- Order 1: goods excl. VAT 73,560 → incl. VAT 80,916 → +3,000 shipping = 83,916 (asserted by the script).
- `sync_bom.py` finds the Order 1 status column by the "Status (" prefix; lab-kit sheet row 13 = tact switch.
- The `.xlsx` formulas are written by openpyxl and not recalculated here. Open in Excel to refresh.
- Bash heredocs containing `'''` fail in this harness: write patch scripts to the scratchpad and run them.
- Python output with ₩ needs `PYTHONIOENCODING=utf-8` on this machine (cp1252 console).
- IR thermometers read glossy PLA poorly; TC-P01/TC-M08 specify thermocouples.

## Key files
- `README.md`: project index
- `docs/system_specification.md`: R1–R20 with Tier column, architecture (rev Z, v4.3E), §3.1 PLA table
- `docs/mathematical_models.md`: gating, slosh, tilt, charging heat + PLA creep (§4), error budget (§5)
- `docs/verification_matrix.md`: test cases TC-* with Tier
- `docs/project_development_roadmap.md`: 4-week plan to 2026-12-01, Tier 1/2, risks
- `procurement/bom_financial_schedule.md`, `procurement/SmartBottle_Component_BOM.xlsx`, `procurement/sync_bom.py`
- `tests/systems_calcs.py`: reproduces the math numbers. Run it after changing assumptions.
