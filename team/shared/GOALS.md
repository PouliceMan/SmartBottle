# SmartBottle — Shared Goals

**Owned by the whole group.** Change this file only through a pull request that every member has approved.
Seeded on 2026-11-03 from Poul's `docs/system_specification.md` (§2 requirements). Where this file and that one
disagree, raise it in `ALIGNMENT.md` and settle it in `DECISIONS.md`.

## 1. Product goal
A hydration-monitor base for a commercial tumbler (EQI2008 Engineering Design, SKKU, Fall 2026). The tumbler sits in a
cradle on one load cell; the base logs how much the user drinks and gives silent feedback through an LED ring and a phone
app (BLE). Fluid touches only the tumbler.

## 2. Key requirements (proposed baseline: confirm or challenge by PR)
| # | Requirement | Target |
|---|---|---|
| R1 | Fluid contacts only the COTS tumbler | zero fluid contact with prints or electronics |
| R2 | Fits common Korean tumblers | OD Ø70–74 mm |
| R3 | Base envelope | OD ≤ Ø86 mm |
| R4 | Static volume accuracy | ≤ ±3.0 mL, 0–500 mL |
| R5 | Intake-event accuracy | ≤ ±5.0 mL per event |
| R6 | No false intake events | 0 false events from handling, desk bumps or tilt > 3° |
| R10 | Silent product | no audible device |
| R11 | Safe charging | LiPo surface ≤ 42 °C during a full charge |
| R13 | Budget | total spend ≤ ₩300,000 incl. VAT |
| R18 | Battery runtime | ≈ 8 days per charge |
| R19 | Daily goal | 2000 mL default, adjustable over BLE, resets at midnight |

Full list with verification methods: [`docs/system_specification.md`](../../docs/system_specification.md).

## 3. Milestones
| Date | Milestone | Owner |
|---|---|---|
| 2026-10-19 | Progress presentation | done |
| 2026-10-28 | First PLA print (v4.3E) + fit test | Poul |
| 2026-11-06 23:59 | Course video W09 (attendance, each member) | all |
| 2026-12-01 | **Tier 0 prototype complete** (proposed by Poul; see `docs/PROJECT_STATE.md` §2.5) | all |
| *not announced* | Final presentation / demo (course, see `COURSE.md`) | all |

## 4. Who does what
| Member | Area | Workspace |
|---|---|---|
| Poul | mechanical / CAD, electronics, firmware, systems (agent team) | domain folders + `team/members/poul/` |
| dong-hoon | _to be filled in by dong-hoon_ | `team/members/dong-hoon/` |
| kyung-won | _to be filled in by kyung-won_ | `team/members/kyung-won/` |
| min-Joo | _to be filled in by min-Joo_ | `team/members/min-joo/` |
