"""Recompute the SmartBottle budget and sync SmartBottle_Component_BOM.xlsx (owner: systems-expert).

Single source for the numbers in procurement/bom_financial_schedule.md.
  python procurement/sync_bom.py          -> prints totals, updates the workbook (idempotent)
  python procurement/sync_bom.py --check  -> prints totals only
Amounts in KRW. DeviceMart unit prices are excl. VAT (10 % added per line, rounded).
Extras in hand (M4/M5 screws, 2026-11-03): bought, cost NOT RECORDED; an ESTIMATE incl. VAT is carried so the
reserve stays conservative. Replace it with the receipt value if one turns up.
Tier 2 optional parts (BOM section 2.1) are ESTIMATES incl. VAT. Tier 0 ("rev Z", 2026-11-03) buys no further
electrical parts, so they are reported as a worst case ("reserve if Tier 2 parts are bought"), not as spend.
"""
import sys
from pathlib import Path

BUDGET = 300_000
SHIPPING_ORDER1 = 3_000
VAT = 0.10

ORDER1_STATUS_HEADER = "Status (2026-10-26)"
RECEIVED = "Received 2026-10-26"

# (DeviceMart no., short name, unit price excl. VAT, qty, status)
ORDER1 = [
    ("15193215", "ESP32-C3 SuperMini", 7_500, 2, RECEIVED),
    ("1326932", "WS2812B 24 ring", 2_000, 1, RECEIVED),
    ("15961057", "Load cell 1 kg VLT-LCS002", 6_600, 1, RECEIVED),
    ("1327440", "HX711 module", 1_700, 1, RECEIVED),
    ("1247052", "MPU-6050 GY-521", 4_500, 1, RECEIVED),
    ("1311755", "0.96in I2C OLED", 9_800, 1, RECEIVED + " - DROPPED from design 2026-10-12 (bench aid only)"),
    ("12242275", "Qi 5 V 1 A TX+RX set", 8_000, 1, RECEIVED),
    ("14480641", "TP4056 USB-C", 980, 2, RECEIVED),
    ("1376863", "LiPo TW102050 1000 mAh", 5_500, 1, RECEIVED),
    ("16034645", "M3 SUS socket screw kit", 12_500, 1, RECEIVED),
    ("1067969", "M3x5 Spredsert insert", 600, 10, RECEIVED),
]

# Extras in hand: (item, spec, qty, cost estimate incl. VAT, purpose)
# Filament: every printed part is PLA (user decision 2026-10-26); PLA comes from lab stock for the lab
# Bambu Lab PLA printers -> not a purchase (decided 2026-10-17).
# The ERM motor was dropped (2026-10-17) and is not bought.
# M4/M5 screws: in hand 2026-11-03 (O40 closed), cost not recorded -> estimate of one pack each, no shipping.
EXTRAS_STATUS = "In hand 2026-11-03 - cost not recorded (estimate)"
EXTRAS_IN_HAND = [
    ("M4x10 socket screw", "SUS304 (need 2)", 1, 1_500, "Load-cell live end (Part 1 cup)"),
    ("M5x10 socket screw", "SUS304 (need 1)", 1, 1_500, "Load-cell fixed end (Part 4)"),
]

# Tier 2 optional parts (BOM section 2.1), not bought; Tier 0 rev Z needs none of them (O38 closed for Tier 0).
# (id, item, role, qty, unit price incl. VAT ESTIMATE)
# P5 silicone thermal pad removed 2026-10-26: O18 (2026-10-17) decided no conductive pad.
# P6 2.4 kohm R_PROG removed 2026-11-03: the prototype charges at the stock 1 A (R_PROG 1.2 kohm kept).
TIER2_OPTIONAL = [
    ("P1", "1N5819 / SS14 Schottky", "D1 Qi/USB OR-ing, D2 power-path load diode (rev C)", 2, 150),
    ("P2", "Ferrite bead 600 ohm @ 100 MHz (or 0 ohm)", "AGND-DGND star point (0 ohm link in Tier 0)", 1, 400),
    ("P3", "10 uF + 100 nF set", "Extra HX711 AVDD decoupling", 1, 400),
    ("P4", "470 uF >= 6.3 V + 100 nF set", "WS2812B bulk cap (330 ohm DIN resistor is in the lab kit)", 1, 500),
    ("P7", "100 kohm resistor", "Battery divider to GPIO1 (Tier 0: kit 10 kohm)", 2, 0),
    ("P8", "P-FET AO3401A-class, SOT-23", "Q1 power path, Q2 LED-ring switch (rev C)", 2, 500),
    ("P9", "N-FET 2N7002, SOT-23", "Q3 ring-switch level shift (rev C)", 1, 300),
    ("P10", "SOT-23 to DIP adapter", "Breadboard/perfboard Q1-Q3", 3, 500),
]

# Lab-kit inventory notes kept in sync with procurement/lab_kits_inventory.md (sheet row -> column H text)
LAB_NOTES = {
    11: 'Sensor dividers and general use (the ERM/haptic MOSFET was dropped 2026-10-17).',
    12: 'I2C pull-ups and tare-button pull-up if needed (motor-control use dropped with the ERM, 2026-10-17).',
    13: 'Tare / progress button in the prototype (user 2026-11-03, O37); Part 5 pocket enlarged for 12 x 12.',
    22: 'Not used: LDR dropped from the design 2026-10-17 (needs a window and sees its own LEDs).',
}
LAB_STATUS = {13: "USED IN PRODUCT", 22: "NOT USED"}


def line_incl_vat(unit: int, qty: int) -> int:
    return round(unit * qty * (1 + VAT))


def totals() -> dict:
    goods_ex = sum(u * q for _, _, u, q, _ in ORDER1)
    goods_in = sum(line_incl_vat(u, q) for _, _, u, q, _ in ORDER1)
    order1 = goods_in + SHIPPING_ORDER1
    oled = next(line_incl_vat(u, q) for n, _, u, q, _ in ORDER1 if n == "1311755")
    extras = sum(q * p for _, _, q, p, _ in EXTRAS_IN_HAND)
    tier2 = sum(q * p for _, _, _, q, p in TIER2_OPTIONAL)
    return {
        "goods_ex_vat": goods_ex,
        "goods_incl_vat": goods_in,
        "order1_total": order1,
        "oled_sunk": oled,
        "reserve_after_order1": BUDGET - order1,
        "extras_in_hand_estimate": extras,
        "reserve_after_extras": BUDGET - order1 - extras,
        "tier2_optional_estimate": tier2,
        "reserve_if_tier2_bought": BUDGET - order1 - extras - tier2,
    }


def sync_xlsx(path: Path, t: dict) -> None:
    import openpyxl
    from openpyxl.styles import Font

    wb = openpyxl.load_workbook(path)
    ws = wb["DeviceMart_Primary_Order"]

    # Status column after the last header in row 10
    header_row = 10
    status_col = None
    for c in range(1, ws.max_column + 2):
        v = ws.cell(header_row, c).value
        if isinstance(v, str) and v.startswith("Status ("):
            status_col = c
            break
        if v is None:
            status_col = c
            break
    ws.cell(header_row, status_col, ORDER1_STATUS_HEADER).font = Font(bold=True)
    status = {n: s for n, _, _, _, s in ORDER1}
    for r in range(11, 22):
        part_no = str(ws.cell(r, 4).value)
        if part_no in status:
            ws.cell(r, status_col, status[part_no])
            assert ws.cell(r, 5).value == next(u for n, _, u, _, _ in ORDER1 if n == part_no), part_no

    # Extras-in-hand sheet (rebuilt every run; replaces the old Planned_v4_Purchases sheet)
    for old in ("Planned_v4_Purchases", "Lab_Bin_First_Parts"):
        if old in wb.sheetnames:
            del wb[old]
    name = "Extras_In_Hand"
    if name in wb.sheetnames:
        del wb[name]
    ps = wb.create_sheet(name)
    ps["A1"] = "Extras in hand (bought 2026-11-03, cost not recorded) - ESTIMATES incl. VAT"
    ps["A1"].font = Font(bold=True)
    hdr = ["Item", "Spec", "Qty", "Cost incl. VAT (estimate)", "Total (estimate)", "Purpose", "Status"]
    for c, h in enumerate(hdr, 1):
        ps.cell(3, c, h).font = Font(bold=True)
    for i, (item, spec, q, p, why) in enumerate(EXTRAS_IN_HAND):
        r = 4 + i
        ps.cell(r, 1, item); ps.cell(r, 2, spec); ps.cell(r, 3, q); ps.cell(r, 4, p)
        ps.cell(r, 5, f"=C{r}*D{r}"); ps.cell(r, 6, why); ps.cell(r, 7, EXTRAS_STATUS)
    last = 3 + len(EXTRAS_IN_HAND)
    tot_row = last + 1
    ps.cell(tot_row, 1, "TOTAL (estimate)").font = Font(bold=True)
    ps.cell(tot_row, 5, f"=SUM(E4:E{last})").font = Font(bold=True)

    # Tier 2 optional sheet (rebuilt every run)
    lname = "Tier2_Optional_Parts"
    if lname in wb.sheetnames:
        del wb[lname]
    lb = wb.create_sheet(lname)
    lb["A1"] = "Tier 2 optional parts - not bought; Tier 0 (rev Z) needs none. ESTIMATES incl. VAT if bought"
    lb["A1"].font = Font(bold=True)
    for c, h in enumerate(["ID", "Item", "Role", "Qty", "Unit price incl. VAT (estimate)", "Total (estimate)"], 1):
        lb.cell(3, c, h).font = Font(bold=True)
    for i, (pid, item, role, q, p) in enumerate(TIER2_OPTIONAL):
        r = 4 + i
        lb.cell(r, 1, pid); lb.cell(r, 2, item); lb.cell(r, 3, role); lb.cell(r, 4, q); lb.cell(r, 5, p)
        lb.cell(r, 6, f"=D{r}*E{r}")
    llast = 3 + len(TIER2_OPTIONAL)
    lb.cell(llast + 1, 1, "TOTAL (estimate, worst case)").font = Font(bold=True)
    lb.cell(llast + 1, 6, f"=SUM(F4:F{llast})").font = Font(bold=True)
    lb.cell(llast + 3, 1, "P5 silicone thermal pad removed 2026-10-26 (O18: no conductive pad).")
    lb.cell(llast + 4, 1, "P6 2.4 kohm R_PROG removed 2026-11-03 (stock 1 A charging kept).")

    # Lab-kit notes (ERM and LDR dropped 2026-10-17)
    ls = wb["Lab_Kits_Inventory"]
    for r, note in LAB_NOTES.items():
        ls.cell(r, 8, note)
    for r, st in LAB_STATUS.items():
        ls.cell(r, 7, st)

    # Budget summary rows on the main sheet
    ws["E5"] = "Reserve after Order 1 (recorded spend)"
    ws["B7"] = "M4/M5 screws in hand, cost not recorded (estimate)"
    ws["C7"] = f"='{name}'!E{tot_row}"
    ws["E6"] = "Reserve after screws (estimate)"
    ws["F6"] = "=F5-C7"
    ws["B8"] = "OLED ordered but dropped (sunk, incl. VAT)"
    ws["C8"] = "=H16"
    ws["E7"] = "Reserve if all Tier 2 parts are bought (estimate)"
    ws["F7"] = f"=F6-'{lname}'!F{llast + 1}"
    wb.save(path)


def main() -> None:
    t = totals()
    for k, v in t.items():
        print(f"{k:<24s} {v:>9,d} KRW")
    assert t["goods_ex_vat"] == 73_560 and t["order1_total"] == 83_916, "Order 1 no longer matches the placed order"
    assert t["reserve_after_extras"] >= 0, "Over budget"
    assert not any("filament" in i.lower() or i.lower().startswith("erm") for i, *_ in EXTRAS_IN_HAND), "filament/ERM is not spend"
    assert not any("thermal pad" in item.lower() for _, item, *_ in TIER2_OPTIONAL), "O18: no conductive thermal pad"
    assert not any("2.4 kohm" in item for _, item, *_ in TIER2_OPTIONAL), "1 A kept: no R_PROG swap"
    assert t["reserve_if_tier2_bought"] >= 0, "Over budget if all Tier 2 parts are bought"
    if "--check" not in sys.argv:
        path = Path(__file__).with_name("SmartBottle_Component_BOM.xlsx")
        sync_xlsx(path, t)
        print(f"Synced {path.name}")


if __name__ == "__main__":
    main()
