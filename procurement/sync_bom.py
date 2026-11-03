"""Recompute the SmartBottle budget and sync SmartBottle_Component_BOM.xlsx (owner: systems-expert).

Single source for the numbers in procurement/bom_financial_schedule.md.
  python procurement/sync_bom.py          -> prints totals, updates the workbook (idempotent)
  python procurement/sync_bom.py --check  -> prints totals only
Amounts in KRW. DeviceMart unit prices are excl. VAT (10 % added per line, rounded).
Planned v4 extras are ESTIMATES incl. VAT; replace them with real quotes when bought.
Lab-bin-first parts (BOM section 2.1) are ESTIMATES incl. VAT; they cost 0 if the lab bins have them, so they
are reported as a worst case ("reserve if all bought") and not as committed or planned spend.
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

# (item, spec, qty, unit price incl. VAT ESTIMATE, purpose)
# Filament: every printed part is PLA (user decision 2026-10-26); PLA comes from lab stock for the lab
# Bambu Lab PLA printers -> not a purchase (decided 2026-10-17).
# The ERM motor was dropped (2026-10-17) and is not bought.
PLANNED_V4 = [
    ("M4x10 socket screw", "SUS304, pack (need 2)", 1, 1_500,
     "Load-cell live end (Part 1). Under review: M3-only study, mechanical/proposals/m3_only_fixings.md"),
    ("M5x10 socket screw", "SUS304, pack (need 1)", 1, 1_500,
     "Load-cell fixed end (Part 4). Under review: M3-only study, mechanical/proposals/m3_only_fixings.md"),
    ("Shipping", "one order (0 if bought in person)", 1, 3_000, "Delivery"),
]

# Lab-bin-first parts (BOM section 2.1): ask the SKKU lab bins first, buy only what is missing (O38).
# (id, item, role, qty, unit price incl. VAT ESTIMATE)
# P5 silicone thermal pad removed 2026-10-26: O18 (2026-10-17) decided no conductive pad.
LAB_BIN_FIRST = [
    ("P1", "1N5819 / SS14 Schottky", "D1 Qi/USB OR-ing, D2 power-path load diode", 2, 150),
    ("P2", "Ferrite bead 600 ohm @ 100 MHz (or 0 ohm)", "AGND-DGND star point", 1, 400),
    ("P3", "10 uF + 100 nF set", "HX711 AVDD decoupling", 1, 400),
    ("P4", "470 uF >= 6.3 V + 100 nF + 330 ohm set", "WS2812B bulk cap and DIN series resistor", 1, 500),
    ("P6", "2.4 kohm SMD resistor (0603 assumed)", "R_PROG swap -> 500 mA, both TP4056 modules", 2, 50),
    ("P7", "100 kohm resistor", "Battery divider to GPIO1", 2, 0),
    ("P8", "P-FET AO3401A-class, SOT-23", "Q1 power path, Q2 LED-ring switch", 2, 500),
    ("P9", "N-FET 2N7002, SOT-23", "Q3 ring-switch level shift", 1, 300),
    ("P10", "SOT-23 to DIP adapter", "Breadboard/perfboard Q1-Q3", 3, 500),
]

# Lab-kit inventory notes kept in sync with procurement/lab_kits_inventory.md (sheet row -> column H text)
LAB_NOTES = {
    11: 'Sensor dividers and general use (the ERM/haptic MOSFET was dropped 2026-10-17).',
    12: 'I2C pull-ups and tare-button pull-up if needed (motor-control use dropped with the ERM, 2026-10-17).',
    22: 'Not used: LDR dropped from the design 2026-10-17 (needs a window and sees its own LEDs).',
}
LAB_STATUS = {22: "NOT USED"}


def line_incl_vat(unit: int, qty: int) -> int:
    return round(unit * qty * (1 + VAT))


def totals() -> dict:
    goods_ex = sum(u * q for _, _, u, q, _ in ORDER1)
    goods_in = sum(line_incl_vat(u, q) for _, _, u, q, _ in ORDER1)
    order1 = goods_in + SHIPPING_ORDER1
    oled = next(line_incl_vat(u, q) for n, _, u, q, _ in ORDER1 if n == "1311755")
    planned = sum(q * p for _, _, q, p, _ in PLANNED_V4)
    lab_bin = sum(q * p for _, _, _, q, p in LAB_BIN_FIRST)
    return {
        "goods_ex_vat": goods_ex,
        "goods_incl_vat": goods_in,
        "order1_total": order1,
        "oled_sunk": oled,
        "reserve_after_order1": BUDGET - order1,
        "planned_v4_estimate": planned,
        "reserve_after_planned": BUDGET - order1 - planned,
        "lab_bin_first_estimate": lab_bin,
        "reserve_if_all_bought": BUDGET - order1 - planned - lab_bin,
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

    # Planned v4 sheet (rebuilt every run)
    name = "Planned_v4_Purchases"
    if name in wb.sheetnames:
        del wb[name]
    ps = wb.create_sheet(name)
    ps["A1"] = "Planned v4 purchases - ESTIMATES incl. VAT (replace with real quotes)"
    ps["A1"].font = Font(bold=True)
    hdr = ["Item", "Spec", "Qty", "Unit price incl. VAT (estimate)", "Total (estimate)", "Purpose"]
    for c, h in enumerate(hdr, 1):
        ps.cell(3, c, h).font = Font(bold=True)
    for i, (item, spec, q, p, why) in enumerate(PLANNED_V4):
        r = 4 + i
        ps.cell(r, 1, item); ps.cell(r, 2, spec); ps.cell(r, 3, q); ps.cell(r, 4, p)
        ps.cell(r, 5, f"=C{r}*D{r}"); ps.cell(r, 6, why)
    last = 3 + len(PLANNED_V4)
    tot_row = last + 1
    ps.cell(tot_row, 1, "TOTAL (estimate)").font = Font(bold=True)
    ps.cell(tot_row, 5, f"=SUM(E4:E{last})").font = Font(bold=True)

    # Lab-bin-first sheet (rebuilt every run)
    lname = "Lab_Bin_First_Parts"
    if lname in wb.sheetnames:
        del wb[lname]
    lb = wb.create_sheet(lname)
    lb["A1"] = "Lab-bin-first parts - ask the lab bins first; ESTIMATES incl. VAT if bought (0 if in the bins)"
    lb["A1"].font = Font(bold=True)
    for c, h in enumerate(["ID", "Item", "Role", "Qty", "Unit price incl. VAT (estimate)", "Total (estimate)"], 1):
        lb.cell(3, c, h).font = Font(bold=True)
    for i, (pid, item, role, q, p) in enumerate(LAB_BIN_FIRST):
        r = 4 + i
        lb.cell(r, 1, pid); lb.cell(r, 2, item); lb.cell(r, 3, role); lb.cell(r, 4, q); lb.cell(r, 5, p)
        lb.cell(r, 6, f"=D{r}*E{r}")
    llast = 3 + len(LAB_BIN_FIRST)
    lb.cell(llast + 1, 1, "TOTAL (estimate, worst case)").font = Font(bold=True)
    lb.cell(llast + 1, 6, f"=SUM(F4:F{llast})").font = Font(bold=True)
    lb.cell(llast + 3, 1, "P5 silicone thermal pad removed 2026-10-26 (O18: no conductive pad).")

    # Lab-kit notes (ERM and LDR dropped 2026-10-17)
    ls = wb["Lab_Kits_Inventory"]
    for r, note in LAB_NOTES.items():
        ls.cell(r, 8, note)
    for r, st in LAB_STATUS.items():
        ls.cell(r, 7, st)

    # Budget summary rows on the main sheet
    ws["B7"] = "Planned v4 purchases (estimate)"
    ws["C7"] = f"='{name}'!E{tot_row}"
    ws["E6"] = "Reserve after planned (estimate)"
    ws["F6"] = "=F5-C7"
    ws["B8"] = "OLED ordered but dropped (sunk, incl. VAT)"
    ws["C8"] = "=H16"
    ws["E7"] = "Reserve if all lab-bin parts are bought (estimate)"
    ws["F7"] = f"=F6-'{lname}'!F{llast + 1}"
    wb.save(path)


def main() -> None:
    t = totals()
    for k, v in t.items():
        print(f"{k:<24s} {v:>9,d} KRW")
    assert t["goods_ex_vat"] == 73_560 and t["order1_total"] == 83_916, "Order 1 no longer matches the placed order"
    assert t["reserve_after_planned"] >= 0, "Over budget"
    assert not any("filament" in i.lower() or i.lower().startswith("erm") for i, *_ in PLANNED_V4), "filament/ERM is not planned spend"
    assert not any("thermal pad" in item.lower() for _, item, *_ in LAB_BIN_FIRST), "O18: no conductive thermal pad"
    assert t["reserve_if_all_bought"] >= 0, "Over budget if all lab-bin parts are bought"
    if "--check" not in sys.argv:
        path = Path(__file__).with_name("SmartBottle_Component_BOM.xlsx")
        sync_xlsx(path, t)
        print(f"Synced {path.name}")


if __name__ == "__main__":
    main()
