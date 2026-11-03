> **Historical record (v3 build + v4 decisions of 2026-10-12).** The current design record is `v4_design_review.md`; item-by-item status of §4 is in its §6. Kept for history; move to `archive/` once `docs/PROJECT_STATE.md` and the agent file point to the v4 record.

# SmartBottle CAD v3.0 — Change Log & Design Review

Build script: `mechanical/scripts/build_smartbottle_v3.py` (SolidWorks via SolidWorksMCP).
Outputs (archived): `mechanical/archive/cad/v2_v3/SmartBottle_v3.0_*.SLDPRT|SLDASM` (except the diffuser, still in `cad_models/`), `archive/exports/v3/` (STEP/STL, inspection PNGs).
v2 files are untouched.

## 1. Assembly stack (model Y, mm)

| Item | Y range | Notes |
|---|---|---|
| Part 5 Baseplate | 0 – 10 | back to spec height 10 (was 8) |
| WS2812B ring Ø86/Ø72 | 10 – 12.8 | sits on Part 5, under the diffuser |
| Part 2 Diffuser Ø86/Ø72 | 12.8 – 15.8 | 1.5×45° TIR prism on outer top edge |
| Part 4 Mid-chassis | 10 – 34 | Ø71 spigot through ring ID; Ø79 flange rests on diffuser |
| Load cell | 24 – 30 | on Part 4 pedestal |
| Part 1 Cradle | 18 – 60 | skirt bottom 2.2 above diffuser, tumbler floor at 38 |
| Part 1B Clamp collar | 38 – 60 | seated on cradle shoulder |

Verified in the assembly: all component origins at design positions; interference check reports only the
6 intended collet-crown preloads (6 × 18.4 mm³, ≈0.3 mm radial squeeze). Overload gap 0.35 mm, skirt radial
gap 1.0 mm, thread flank clearance ≈0.15–0.2 mm.

## 2. What changed vs v2

1. **Threads are right-hand now.** v2 used `InsertHelix(Clockwise=True)`, which is left-hand in this setup
   (probed). Tooth/groove profiles now sit at the helix start point, and the collar groove helix is
   phase-matched to the cradle tooth helix (no thread interference).
2. **Cradle thread is one body.** In v2 the swept thread was a separate body that the slits chopped into
   loose pieces; it is now unioned before the slits are cut.
3. **LED ring has a home** (option a): ring on Part 5, Part 2 on top, Part 4 spigot through the ring ID.
   The diffuser is back to the spec's Ø72 ID with a TIR edge.
4. **Part 5:** 10 mm high, LiPo pocket 52×36×6.2, TP4056 pocket sized to the real 17.3×28.15 module
   (v3 draft had shrunk it to 18×22), radial USB-C window and Ø7.2 tare-button port + switch pocket,
   M3 clearance + head recesses on PCD 59.
5. **Part 4:** Ø9 insert bosses for the Part 5 screws, IMU boss with pins, ESP32 pocket, ERM boss/pocket,
   wire pass-throughs, keyways. Pedestal and cradle boss stop 1 mm short of the load-cell centre.
6. **Part 1:** skirt shortened to clear the diffuser; load-cell boss has M3 clearance holes + counterbores in
   the tumbler floor.
7. **Assembly:** exact placement (AddComponent5 places the bbox centre, now compensated), coaxial + height
   mates for the revolved stack, interference check and section views.

## 3. v4 decisions (agreed 2026-10-12)

| Topic | Decision | Consequence for v4 CAD |
|---|---|---|
| Tumbler range | Ø70–73 mm, wider if cheap | Grip must travel ≥2 mm radial |
| Grip | Adjustable collet + one fixed TPU liner (no per-size sleeves) | 8 fingers ≥2 mm thick, ≥22 mm slits, 1 mm TPU liner, ~2 turns of collar travel before a hard stop |
| Materials | Cradle + collar ABS/ASA, liner TPU, base parts PLA | ABS strain limit ~2 % sets finger length; ASA preferred (less warping, UV-stable) |
| Lift-off stop | Bayonet keys | L-shaped keyways in Part 4: drop in, twist ~10°, keys catch under a ledge with clearance |
| Battery | TW102050 (50×20×10, already ordered) | Part 5 grows to 14 mm; battery centred, HX711 beside it |
| Load cell | Keep the ordered VLT-LCS002 (real size **80×12.7×12.7**, M5/M4, not 47×12×6) | Fits Ø86 via a fixed-end window and live-end U-notch in the Part 4 wall plus skirt relief channels; buy M4×10 (2) and M5×10 (1) screws |
| OLED (1311755) | Dropped | No exterior surface left; feedback via LED ring + app |
| ERM motor | Keep (believed to be in the lab kit, but not on `lab_kits_inventory.md`; check) | 1027 pocket in Part 5 |

Verified against DeviceMart pages (2026-10-12): LED ring ID is **71** (not 72) → Part 4 spigot Ø70; HX711 is
**35×22** (not 24×16); ESP32-C3 SuperMini ships with **headers soldered** (~12 mm tall); TW102050 is 20×50×10;
TP4056 USB-C 27.5×16.5; Qi coil ≈Ø40 (RX PCB size not listed: measure); inserts are AMTEC Spredsert M3×5
(press-in, check hole size in AMTEC.pdf).

## 4. Design review — recommended changes

Ranked by impact. Items marked **(decide)** need a team decision before v4.

1. **The collet does not grip any tumbler in the target range (decide).** With the collar seated, the crown
   squeeze is ≈0.3 mm radial, so the finger bore closes from Ø74.4 to ≈Ø73.8. Spec tumblers are ≤Ø73.0, so
   there is still ≈0.4 mm radial play. The collar also bottoms out on the shoulder, so the squeeze is fixed
   and cannot be tightened. Options: steeper/longer cone with 2–3 mm axial travel before the shoulder
   stop (≈1.5–2 mm radial range), or swappable TPU liner sleeves per tumbler family.
2. **Collet fingers are only 1.1 mm thick** (R37.2→R38.3) in the shaft zone — below the 1.6 mm (4 perimeter)
   DFM rule; they will crack at the slit roots. Target ≥2 mm (move the bore or the thread/OD).
3. **No lift-off stop.** The cradle is screwed to the load cell; lifting the tumbler while the collet grips
   pulls the load cell in tension with nothing to stop it (only the downward 0.35 mm stop exists). Add an
   upward stop, e.g. closing the top of the Part 4 keyways so the cradle keys catch.
4. **Load-cell geometry is unverified.** The placeholder has holes at Z ±3.5 / ±18.5, leaving only ~7 mm of
   free span between the fixed and live supports. Measure the real DeviceMart 15961057 cell (hole pitch,
   strain-zone length) and update pedestal/boss lengths.
5. **Battery mismatch.** BOM lists TW102050 (10 mm thick); the CAD (and the old 52×35×6.2 pocket) only fits a
   ~5.5 mm cell (603450-type, 50×34×5.5). Buy the thin cell or rework Part 5.
6. **Qi coil sits 2.3 mm under the LiPo.** Make sure the RX coil has a ferrite backing sheet, otherwise the
   pouch/PCB above it will heat and kill coupling.
7. **Condensation path.** The tumbler well floor is closed, and the open top of Part 4 (electronics) is
   directly below the cradle floor. Add a drip edge/outer drainage channel (not weep holes into Part 4).
8. **HX711 has no seat** in Part 4 (all floor space near the cell is used). Plan a vertical wall mount or a
   pocket in Part 5.
9. **ERM motor is in the stationary base.** The user only feels it if a hand is on the base; it also shakes the
   load-cell pedestal (firmware blanking exists). Consider whether haptics belong in the base at all.
10. **Anti-rotation keys can shunt the load path** if lateral load pushes a key against its slot wall (0.5 mm
    per side). Acceptable, but keep the clearance generous when printing.

## 5. v4 build (2026-10-12)

Script: `mechanical/scripts/build_smartbottle_v4.py` (reuses the v3 builder). Only changed parts were rebuilt;
`SmartBottle_v3.0_Part2_DiffuserRing` and the existing COTS models are reused. Outputs (archived 2026-11-03) in `archive/cad/v4.0/`
(`SmartBottle_v4.0_*`) and `archive/exports/v4/`.

| Item | v4 value |
|---|---|
| Height | 14 base · 72 at finger tips · collar top 78.5 open / 72.5 clamped |
| Collet | 12 fingers × 1.8 mm × 20 mm on a 10 mm threaded band, bore Ø76, 1 mm TPU liner (Ø74) |
| Grip | 20° cone, 2 turns (6 mm) = 2.2 mm radial squeeze per finger → about Ø69.6–74 tumblers |
| Thread | RH, P3, ~0.45 mm flank clearance, 1.6 mm lead-in counterbore in the collar |
| Load cell | 80 mm VLT-LCS002 at Y 22–34.7; fixed (M5) end in a wall window, live (M4) end in a U-notch |
| Fasteners to buy | M5×10 ×1 (fixed end, from below), M4×10 ×2 (live end, from the tumbler floor) |
| Base screws | 4 × M3×16 from below into Part 4 inserts (PCD Ø59.1) |

Assembly check: all origins at design positions; interference check clean except where noted in the build log.
The collar is modelled at first contact (fingers unloaded); fully tightened it sits 6 mm lower.

### Still open
- Measure the Qi **RX PCB** and give it a pocket (only the Ø40 coil is modelled).
- Check the AMTEC Spredsert hole size (AMTEC.pdf) or print a test coupon before printing Part 4.
- ESP32-C3 headers: clip the pins or confirm the ~12 mm height clears (24 mm is free above the pocket).
- Confirm the ERM coin motor is actually in the lab kit (not listed in `lab_kits_inventory.md`).
- Only one screw holds the fixed end (the outer M5 hole sits over the LED ring); the wall window carries the
  moment. Verify stiffness on the first print.
- Print a cradle + collar pair first to tune finger thickness / thread clearance before the full stack.
