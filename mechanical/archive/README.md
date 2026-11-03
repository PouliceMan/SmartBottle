# mechanical/archive — superseded material (do not build or print from here)

The current design is **CAD v4.3E** (concept E), with **v4.2** (collet) as the fallback. Both live outside this folder:
`cad_models/` (SLDPRT/SLDASM), `cad_models/exports/v4.3E/` and `exports/v4.2/` (STEP/STL), `print/` (sliced projects),
`scripts/` (builders). Record: `../v4_design_review.md`. Everything here is kept for history only.
Merged into this one folder on 2026-11-03 (Phase B cleanup); every move is logged in `0DTU-Sunshine/_Meta/MOVE_LOG.txt`.

| Folder | What | Why archived |
|---|---|---|
| `cad/v1/` | v1.0 parts + assembly, `ARCHIVE_MANIFEST_v1.0.md` | First concept, replaced by v2 |
| `cad/v2_v3/` | v2.0 and v3.0 parts + assemblies | Replaced by v4. **Exception:** `SmartBottle_v3.0_Part2_DiffuserRing.SLDPRT` is still used by v4.2/v4.3E and stays in `cad_models/` |
| `cad/v4.0/` | v4.0 parts + assembly (TPU liner collet) | Replaced by v4.1 (2026-10-17) |
| `cad/v4.1/` | v4.1 parts + assembly | Replaced by v4.2 (2026-10-19). **Exception:** `SmartBottle_v4.1_Part1_Cradle.SLDPRT` stays in `cad_models/`, because the `m4check` step of `build_smartbottle_v4_2.py` opens it |
| `exports/v1` … `exports/v4.1` | STEP/STL/PNG exports of v1, v2, v3, v4.0, v4.1 | Superseded. `exports/v2/` STLs are still read by `scripts/generate_exploded_view.py` (v2-era slide) |
| `print/` | ASA/TPU `.gcode.3mf` projects, ASA/TPU filament profiles (`profiles/f_asa.json`, `f_tpu.json`), operator sheet `TODAY_2026-10-28.md` | All printed parts are PLA since 2026-10-26; the 2026-10-28 print day is over. `build_print_projects.py` can still rebuild the archived projects (`ARCHIVED`, built only when named) |
| `scripts/v1/`, `scripts/v2_v3/` | v1–v3 SolidWorks scripts, COTS search tools, scratch | Replaced by `scripts/build_smartbottle_v3.py` … `v4_3E.py` |
| `docs/` | `onshape_modeling_plan.md`, `solidworks_feature_recipes_v1.md` | Onshape abandoned 2026-10-17; recipes superseded by the Python builders |
| `presentation_scratch/` | `Test_*.png`, `temp_exploded_3d.png` | Scratch images from the slide scripts (the slides themselves are in `../../presentation/cad_infographics/`) |

Note: the superseded builders (`build_smartbottle_v3.py`, `v4.py`, `v4_1.py`, `build_print_aids_v4_1.py`) stay in `scripts/`
because v4.2/v4.3E import them as libraries. Running their own `main()` would recreate `cad_models/exports/v3|v4|v4.1/`;
do not do that.
