"""
archive_v1_models.py
====================
Archives all v1.0 SmartBottle CAD models, exports, and inspection images
according to engineering best practices before commencing v2.0 development.
"""

import shutil
from pathlib import Path

BASE_DIR = Path(r"C:\Sunshine\Semestre\5. semester (Efteraar 2026 - SKKU)\EQI2008 Engineering Design\03 Projekter & Eget Arbejde\SmartBottle")
CAD_DIR = BASE_DIR / "mechanical" / "cad_models"
EXPORTS_DIR = CAD_DIR / "exports"
SCRIPTS_DIR = BASE_DIR / "mechanical" / "scripts"
DOC_DIR = BASE_DIR / "doc"

# Create archive directories
v1_cad_archive = CAD_DIR / "archive" / "v1"
v1_exports_archive = EXPORTS_DIR / "archive" / "v1"
v1_insp_archive = v1_exports_archive / "inspection"
v1_scripts_archive = SCRIPTS_DIR / "archive" / "v1"
v1_doc_archive = DOC_DIR / "archive" / "v1"

for d in [v1_cad_archive, v1_exports_archive, v1_insp_archive, v1_scripts_archive, v1_doc_archive]:
    d.mkdir(parents=True, exist_ok=True)
    print(f"Created dir: {d}")

# 1. Archive CAD models
cad_files = [
    ("SmartBottle_Part1_Cradle.SLDPRT", "SmartBottle_v1.0_Part1_Cradle.SLDPRT"),
    ("SmartBottle_Part1B_ClampCollar.SLDPRT", "SmartBottle_v1.0_Part1B_ClampCollar.SLDPRT"),
    ("SmartBottle_Part2_DiffuserRing.SLDPRT", "SmartBottle_v1.0_Part2_DiffuserRing.SLDPRT"),
    ("SmartBottle_Part4_MidChassis.SLDPRT", "SmartBottle_v1.0_Part4_MidChassis.SLDPRT"),
    ("SmartBottle_Part5_Baseplate.SLDPRT", "SmartBottle_v1.0_Part5_Baseplate.SLDPRT"),
    ("SmartBottle_Master_Assembly.SLDASM", "SmartBottle_v1.0_Master_Assembly.SLDASM")
]

for src_name, dst_name in cad_files:
    src = CAD_DIR / src_name
    if src.exists():
        shutil.copy2(src, v1_cad_archive / dst_name)
        print(f"Archived CAD: {src_name} -> {dst_name}")

# 2. Archive exports (STEP & STL)
for ext in ["*.STEP", "*.STL"]:
    for f in EXPORTS_DIR.glob(ext):
        shutil.copy2(f, v1_exports_archive / f.name)
        print(f"Archived Export: {f.name}")

# 3. Archive inspection images
insp_dir = EXPORTS_DIR / "inspection"
if insp_dir.exists():
    count = 0
    for f in insp_dir.glob("*.png"):
        shutil.copy2(f, v1_insp_archive / f.name)
        count += 1
    print(f"Archived {count} inspection images.")

# 4. Write Archive Manifest
manifest = """# SmartBottle CAD Archive Manifest: Version 1.0
**Archival Date:** 2026-10-11
**Reason for Archival:** Architecture Migration from v1.0 to v2.0.

## Summary of v1.0 Architecture
1. **Light Ring Position:** Located at Y = 32.5 - 38.5 mm (upper seam between Cradle and Mid-Chassis).
2. **Cradle Skirt:** Only 6.0 mm exposed height; insufficient for manual two-handed counter-torque.
3. **Torsion Stop:** Two vertically stacked lugs without tangential keyway engagement.
4. **Collet Mechanism:** Cable-gland clamping collet with 15.0° cone, 4.0 mm pitch buttress thread.

## Archived Models
- `SmartBottle_v1.0_Part1_Cradle.SLDPRT`
- `SmartBottle_v1.0_Part1B_ClampCollar.SLDPRT`
- `SmartBottle_v1.0_Part2_DiffuserRing.SLDPRT`
- `SmartBottle_v1.0_Part4_MidChassis.SLDPRT`
- `SmartBottle_v1.0_Part5_Baseplate.SLDPRT`
- `SmartBottle_v1.0_Master_Assembly.SLDASM`

All neutral STEP and STL exports are preserved in `mechanical/cad_models/exports/archive/v1/`.
"""
(v1_cad_archive / "ARCHIVE_MANIFEST_v1.0.md").write_text(manifest, encoding="utf-8")
print("[+] Manifest written successfully.")
