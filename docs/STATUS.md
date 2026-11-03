# Systems Expert — STATUS (2026-11-03)

## Current state
- **README is a "where to find what" index** (2026-11-03, folder cleanup Phase A): start-here table, question-based
  lookup table (all 43 relative links checked to exist), folder tree incl. `presentation/` and `.claude/agents/`,
  archive note. No Onshape mention except the Masterplan.txt historical note.
- **CAD baseline in systems docs = v4.3E concept E, v4.2 fallback.** Spec title, §1 CAD row, R2 note, §3 (new
  v4.3E intro, Grip/Parts/load-path rows; v4.2 rows marked fallback) and §7 doc map updated; verification-matrix
  header + TC-M07 v4.3E note (sleeve pull-out ≥ 20 N, O41); roadmap Stage 3 row + checklist.
- Requirements R1–R20 (`system_specification.md` §2); R20 PLA ≤ 50 °C → TC-P01 + TC-M08.
- DeviceMart order received 2026-10-26; first v4.3E print 2026-10-28. No test case has a recorded result.
- Error budget (math §5) unchanged: worst case ±2.09 mL (42 % of R5), RSS 2σ ±1.19 mL; all inputs *assumed*.
  `tests/systems_calcs.py` passes (last run 2026-10-26; not affected by this task).
- Budget (`sync_bom.py`, 2026-10-26): Order 1 ₩83,916 committed; planned ₩6,000 (estimate) → reserve ₩210,084;
  lab-bin-first parts ≤ ₩4,500 → worst-case reserve ₩205,584. Not touched in this task.

## Open tasks
- Roadmap/verification matrix still describe Stage 4 as the v4.2 cradle + collar plan; rewrite for the v4.3E
  plates A/B/C once the 2026-10-28 print and gauge-ring results are reported by mechanical.
- Spec §3.1 PLA-impact table and math §1 still reason about the collet; revise for concept E (sleeve creep,
  crush-rib preload) after O41 fit test.
- O38: lab-bin check, then buy missing parts; real prices → rerun `sync_bom.py`. O39 O-rings not priced.
- O40 M3 vs M4/M5: update BOM §3 and spec §3 when decided.
- Agree the TC-P04 use profile with firmware (*assumed*). R15 thresholds: retune after TC-U01.
- After Stage 2: replace *assumed* values (HX711 noise, slosh ζ, non-linearity, thermal drift, PLA temperatures)
  in math §2.4/§5 and `tests/systems_calcs.py`.
- After mechanical Phase B cleanup: recheck README paths.

## Hard-won facts / gotchas
- The IMU sits on the static base: it sees lift, set-down and tilt but **not slosh**. The load-cell variance gate
  (σ_LC ≤ 0.30 g) makes readings slosh-safe.
- Slosh f₁₁ ≈ 3.6–3.8 Hz; decay to 5 % takes 2.6–13 s, so a fixed 1.5 s wait is not enough.
- Tilt error mostly cancels in an intake difference: 0.69 g uncompensated at 3°.
- Charging: weighing blocked, **baseline not replaced**; first valid reading after the 120 s cool-down is
  classified against the pre-charge baseline.
- v4.3E exports only the new parts (cradle cup, sleeve, gauges); Parts 2/4/5 and the insert coupon come from
  `exports/v4.2/` (confirmed in `build_print_projects_v4_3E.py`).
- Order 1: goods excl. VAT 73,560 → incl. VAT 80,916 → +3,000 shipping = 83,916 (asserted by the script).
- `sync_bom.py` finds the Order 1 status column by the "Status (" prefix; renaming the header date is safe.
- The `.xlsx` formulas are written by openpyxl and not recalculated here. Open in Excel to refresh.
- Splitting markdown by `"---"` also matches table separator rows; slice on headings instead.
- IR thermometers read glossy PLA poorly; TC-P01/TC-M08 specify thermocouples.
- Verify README links with a shell loop over `](./…)` targets; paths with spaces/`&` break naive tools.

## Key files
- `README.md`: project index
- `docs/system_specification.md`: requirements R1–R20, architecture (§3 v4.3E + v4.2 fallback), §3.1 PLA table
- `docs/mathematical_models.md`: gating, slosh, tilt, charging + PLA creep (§4), error budget (§5)
- `docs/verification_matrix.md`: test cases TC-*
- `docs/project_development_roadmap.md`: stages, decisions, plan
- `procurement/bom_financial_schedule.md`, `procurement/SmartBottle_Component_BOM.xlsx`, `procurement/sync_bom.py`
- `tests/systems_calcs.py`: reproduces the math numbers. Run it after changing assumptions.
