# SmartBottle

Hydration-monitor base for a commercial tumbler (EQI2008 Engineering Design, SKKU, Fall 2026).
The tumbler sits in a swappable PLA sleeve inside a floating cradle that rests on one load cell (CAD **v4.3E
concept E**; v4.2 collet is the fallback). An IMU gates readings to rest periods; a WS2812B light ring and a phone
app (BLE) give silent feedback; one button shows today's progress (short press) or tares (long press).
ESP32-C3 SuperMini, LiPo with USB-C charging at the TP4056's stock 1 A (Qi charging is a Tier 2 stretch goal).
All printed parts are PLA. **Build target:** Tier 0 prototype complete by **2026-12-01**, then Tier 1/2 if time
(`docs/PROJECT_STATE.md` §2.5, plan in [`docs/project_development_roadmap.md`](./docs/project_development_roadmap.md)).

## Start here

| Read | For |
|---|---|
| [`docs/PROJECT_STATE.md`](./docs/PROJECT_STATE.md) | Current baseline, decisions, open issues. **Wins over every other file.** |
| [`CLAUDE.md`](./CLAUDE.md) | Team rules and file ownership |
| [`docs/interfaces.md`](./docs/interfaces.md) | Cross-domain contracts (envelopes, pin map, power) |

Each domain keeps a short `STATUS.md` with its current state: [mechanical](./mechanical/STATUS.md) ·
[electronics](./electronics/STATUS.md) · [firmware](./firmware/STATUS.md) · [systems](./docs/STATUS.md).

## Where to find…

| Question | Look here |
|---|---|
| Current CAD build script? | [`mechanical/scripts/build_smartbottle_v4_3E.py`](./mechanical/scripts/build_smartbottle_v4_3E.py) (SolidWorks 2025 via Python); fallback [`build_smartbottle_v4_2.py`](./mechanical/scripts/build_smartbottle_v4_2.py) |
| SolidWorks parts and assemblies? | [`mechanical/cad_models/`](./mechanical/cad_models/) (`SmartBottle_v4.3E_*`), COTS models in [`cots/`](./mechanical/cad_models/cots/) |
| Latest STEP / STL exports? | [`mechanical/cad_models/exports/v4.3E/`](./mechanical/cad_models/exports/v4.3E/) (cradle, sleeve, gauge rings); Parts 2/4/5 from [`exports/v4.2/`](./mechanical/cad_models/exports/v4.2/) |
| Print files and slicer profiles? | [`mechanical/print/`](./mechanical/print/) (`.gcode.3mf`; past operator sheets in [`archive/print/`](./mechanical/archive/print/)), [`print/profiles/`](./mechanical/print/profiles/) |
| Design review and DFM rules? | [`mechanical/v4_design_review.md`](./mechanical/v4_design_review.md) (§13 = v4.3E) · [`mechanical/custom_parts_dfm.md`](./mechanical/custom_parts_dfm.md) |
| Schematics and pin map? | [`electronics/schematics.md`](./electronics/schematics.md) · pin map in [`docs/interfaces.md`](./docs/interfaces.md) §2 |
| Component data? | [`electronics/components_datasheets.md`](./electronics/components_datasheets.md) · [`mechanical/cots_components.md`](./mechanical/cots_components.md) |
| Bench test plan? | [`electronics/bench_test_plan.md`](./electronics/bench_test_plan.md) |
| Firmware main sketch? | [`firmware/src/SmartBottle/SmartBottle.ino`](./firmware/src/SmartBottle/SmartBottle.ino) · design: [`firmware/architecture_fsm.md`](./firmware/architecture_fsm.md), [`firmware/ble_protocol.md`](./firmware/ble_protocol.md) |
| Bench test sketches? | [`firmware/src/bench/`](./firmware/src/bench/) (hello, button, hx711, mpu6050, ws2812b, power) |
| Simulations? | Circuit (SPICE): [`electronics/sim/`](./electronics/sim/README.md) · firmware (Wokwi): [`firmware/sim/`](./firmware/sim/README.md) |
| Requirements and measurement math? | [`docs/system_specification.md`](./docs/system_specification.md) · [`docs/mathematical_models.md`](./docs/mathematical_models.md) · checks: [`tests/systems_calcs.py`](./tests/systems_calcs.py) |
| Test cases (verification matrix)? | [`docs/verification_matrix.md`](./docs/verification_matrix.md) |
| Plan and milestones? | [`docs/project_development_roadmap.md`](./docs/project_development_roadmap.md) · later ideas: [`docs/future_roadmap_nice_to_have.md`](./docs/future_roadmap_nice_to_have.md) |
| BOM and budget (₩300,000 cap)? | [`procurement/bom_financial_schedule.md`](./procurement/bom_financial_schedule.md) · [`SmartBottle_Component_BOM.xlsx`](./procurement/SmartBottle_Component_BOM.xlsx) (regenerate with [`sync_bom.py`](./procurement/sync_bom.py)) · [`lab_kits_inventory.md`](./procurement/lab_kits_inventory.md) |
| Presentation material? | [`presentation/poul_slides_v4.1/`](./presentation/poul_slides_v4.1/) · CAD infographics: [`presentation/cad_infographics/`](./presentation/cad_infographics/) · renders: [`presentation/renders/`](./presentation/renders/) |
| Working with the group? | [`team/SETUP.md`](./team/SETUP.md) (join in 10 min) · shared goals [`team/shared/GOALS.md`](./team/shared/GOALS.md) · decisions [`team/shared/DECISIONS.md`](./team/shared/DECISIONS.md) · your workspace `team/members/<you>/` |
| Design proposals and studies? | [`mechanical/proposals/`](./mechanical/proposals/) · [`electronics/proposals/`](./electronics/proposals/) |

## Folder layout

```
SmartBottle/
├── README.md, CLAUDE.md, Masterplan.txt (historical), .gitignore
├── .claude/agents/  agent definitions (mechanical, electronics, firmware, systems experts)
├── docs/            PROJECT_STATE, interfaces, system spec, math, verification matrix, roadmaps, STATUS
├── mechanical/      design review, DFM, COTS list, STATUS
│   ├── scripts/        SolidWorks build + export scripts (Python)
│   ├── cad_models/     .SLDPRT/.SLDASM, cots/, exports/ (v4.3E, v4.2)
│   ├── print/          sliced plates (.gcode.3mf), profiles/, operator sheet
│   └── proposals/      mechanism and fixing studies
├── electronics/     schematics, component data, bench test plan, sim/ (SPICE), proposals/
├── firmware/        FSM + BLE docs, src/SmartBottle (main sketch), src/bench (bench sketches), sim/ (Wokwi)
├── procurement/     BOM (.md + .xlsx), sync_bom.py, lab-kit inventory
├── presentation/    slide images and generator (poul_slides_v4.1)
└── tests/           systems_calcs.py (math checks)
```

`mechanical/archive/` holds superseded material (see its README); do not build from it.
`Masterplan.txt` is the original baseline (Arduino Nano ESP32, Onshape era). It is superseded; do not edit it.
