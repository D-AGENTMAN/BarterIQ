"""Build a clean, generic executive CY Cost Sheet Excel template."""

from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

COUNTRIES = ["DE", "AT", "CH", "SI", "HU", "IT", "US", "GB", "IE", "AU"]
INACTIVE = {"US", "AU"}


def build_cy_template(output_path: Path) -> None:
    wb = Workbook()
    ws = wb.active
    ws.title = "CY_Cost_Sheet"
    ws.views.sheetView[0].showGridLines = False

    hdr_dark = PatternFill("solid", fgColor="334155")
    hdr_mid = PatternFill("solid", fgColor="475569")
    soft_lbl = PatternFill("solid", fgColor="E2E8F0")
    formula_bg = PatternFill("solid", fgColor="F1F5F9")
    muted_row = PatternFill("solid", fgColor="E5E7EB")

    hfont = Font(name="Calibri", size=9, color="FFFFFF", bold=True)
    bfont = Font(name="Calibri", size=9, bold=True, color="0F172A")
    rfont = Font(name="Calibri", size=9, color="0F172A")
    thin = Side(style="thin", color="94A3B8")
    med = Side(style="medium", color="334155")
    grid = Border(left=thin, right=thin, top=thin, bottom=thin)
    tot_bdr = Border(left=thin, right=thin, top=med, bottom=med)

    # Row 1: Article Header Banner
    ws.row_dimensions[1].height = 22
    for ref, val, is_lbl in [
        ("A1", "Item Description", True), ("B1", None, False),
        ("D1", "Theme", True), ("E1", None, False),
        ("G1", "Review Cycle", True), ("H1", "2027 Annual Range", False),
    ]:
        c = ws[ref]
        c.value, c.font, c.border = val, (bfont if is_lbl else rfont), grid
        if is_lbl:
            c.fill = soft_lbl
        c.alignment = Alignment(vertical="center")

    # Row 3-4: Table 1 Grouped Headers (Costs & Pricing)
    ws.row_dimensions[3].height = 20
    ws.row_dimensions[4].height = 24
    for rng, title in [("A3:B3", "Prior Year Cost"), ("C3:D3", "Current Year Indicative & Variance"), ("E3:F3", "Terms & Review")]:
        ws.merge_cells(rng)
        tl = ws[rng.split(":")[0]]
        tl.value, tl.fill, tl.font = title, hdr_dark, hfont
        tl.alignment = Alignment(horizontal="center", vertical="center")
    for col in range(1, 7):
        ws.cell(3, col).border = grid

    t1_hdrs = ["Country", "Prev. Unit Cost", "CY Indicative Price", "% +/- Cost vs PY", "Incoterm", "Qty Review"]
    for col, text in enumerate(t1_hdrs, 1):
        c = ws.cell(4, col, text)
        c.fill, c.font, c.border = hdr_mid, hfont, grid
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    for idx, ctry in enumerate(COUNTRIES):
        r = 5 + idx
        ws.row_dimensions[r].height = 19
        is_off = ctry in INACTIVE
        ws.cell(r, 1, ctry).font = bfont
        ws.cell(r, 2).number_format = "#,##0.00"
        ws.cell(r, 3).number_format = "#,##0.00"
        fc = ws.cell(r, 4, f'=IF(AND(B{r}<>"",C{r}<>""),(C{r}-B{r})/B{r},"")')
        fc.number_format = "+0.0%;-0.0%;0.0%"
        ws.cell(r, 5, "FOB" if not is_off else "")
        ws.cell(r, 6, f'=IF(C{r}="","","No")')
        for col in range(1, 7):
            cell = ws.cell(r, col)
            cell.border = grid
            if col > 1:
                cell.font = rfont
            if is_off:
                cell.fill = muted_row
            elif col in (4, 6):
                cell.fill = formula_bg
            cell.alignment = Alignment(horizontal="center" if col in (1, 5, 6) else "right", vertical="center")

    # Row 15: Supplier Reference Bar + Buying Volume Summary (H4:I7)
    ws.row_dimensions[15].height = 19
    ws["A15"], ws["B15"] = "Supplier (Ref)", "Synthetic Mfg Co."
    ws["A15"].font, ws["B15"].font = bfont, rfont
    ws["A15"].fill, ws["A15"].border, ws["B15"].border = soft_lbl, grid, grid

    ws.merge_cells("H4:I4")
    ws["H4"], ws["H4"].fill, ws["H4"].font = "Buying Volume Summary", hdr_dark, hfont
    ws["H4"].alignment = Alignment(horizontal="center", vertical="center")
    ws["H4"].border, ws["I4"].border = grid, grid
    for r, lbl, formula, fmt in [
        (5, "PY Buying Volume", "=SUMPRODUCT(B5:B14,D18:D27)", "#,##0.00"),
        (6, "CY Buying Volume", "=SUMPRODUCT(C5:C14,E18:E27)", "#,##0.00"),
        (7, "Volume Variance (%)", '=IF(I5>0,(I6-I5)/I5,"")', "+0.0%;-0.0%;0.0%"),
    ]:
        ws.cell(r, 8, lbl).font = bfont
        ws.cell(r, 8).fill, ws.cell(r, 8).border = soft_lbl, grid
        vc = ws.cell(r, 9, formula)
        vc.font, vc.fill, vc.border, vc.number_format = bfont, formula_bg, grid, fmt
        vc.alignment = Alignment(horizontal="right", vertical="center")

    # Row 16-17: Table 2 Grouped Headers (Retail, Quantities, Dates, Case & Packaging)
    ws.row_dimensions[16].height = 20
    ws.row_dimensions[17].height = 24
    for rng, title in [
        ("A16:C16", "Retail Pricing"), ("D16:F16", "Order Quantities"),
        ("G16:H16", "Key Milestones"), ("I16:K16", "Packaging & Case Size"),
    ]:
        ws.merge_cells(rng)
        tl = ws[rng.split(":")[0]]
        tl.value, tl.fill, tl.font = title, hdr_dark, hfont
        tl.alignment = Alignment(horizontal="center", vertical="center")
    for col in range(1, 12):
        ws.cell(16, col).border = grid

    t2_hdrs = [
        "Country", "Prev. Retail Price", "New Retail Price", "Prev. Year Quantity",
        "New Quantity", "% +/- Qty vs PY", "OSD", "CRD", "Packaging Type",
        "PY Case Size", "CY Case Size",
    ]
    for col, text in enumerate(t2_hdrs, 1):
        c = ws.cell(17, col, text)
        c.fill, c.font, c.border = hdr_mid, hfont, grid
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    for idx, ctry in enumerate(COUNTRIES):
        r = 18 + idx
        ws.row_dimensions[r].height = 19
        is_off = ctry in INACTIVE
        ws.cell(r, 1, ctry).font = bfont
        ws.cell(r, 2).number_format = "#,##0.00"
        ws.cell(r, 3).number_format = "#,##0.00"
        ws.cell(r, 4).number_format = "#,##0"
        ws.cell(r, 5).number_format = "#,##0"
        qc = ws.cell(r, 6, f'=IF(AND(D{r}<>"",E{r}<>""),(E{r}-D{r})/D{r},"")')
        qc.number_format = "+0.0%;-0.0%;0.0%"
        ws.cell(r, 10, 12 if not is_off else None)
        ws.cell(r, 11, 12 if not is_off else None)
        for col in range(1, 12):
            cell = ws.cell(r, col)
            cell.border = grid
            if col > 1:
                cell.font = rfont
            if is_off:
                cell.fill = muted_row
            elif col == 6:
                cell.fill = formula_bg
            align = "center" if col in (1, 7, 8, 10, 11) else ("left" if col == 9 else "right")
            cell.alignment = Alignment(horizontal=align, vertical="center")

    # Row 28: TOTAL row
    ws.row_dimensions[28].height = 22
    ws.cell(28, 1, "TOTAL")
    ws.cell(28, 4, "=SUM(D18:D27)").number_format = "#,##0"
    ws.cell(28, 5, "=SUM(E18:E27)").number_format = "#,##0"
    ws.cell(28, 6, '=IF(AND(D28>0,E28>0),(E28-D28)/D28,"")').number_format = "+0.0%;-0.0%;0.0%"
    for col in range(1, 12):
        c = ws.cell(28, col)
        c.font, c.fill, c.border = bfont, formula_bg, tot_bdr
        c.alignment = Alignment(horizontal="center" if col == 1 else "right", vertical="center")

    # Row 30-31: Bottom Article Metadata Strip
    ws["A30"], ws["A30"].font = "Article & Compliance Metadata", bfont
    ws.row_dimensions[31].height = 22
    for ref, val, is_lbl in [
        ("A31", "Brand", True), ("B31", None, False),
        ("D31", "Common Packaging", True), ("E31", None, False),
        ("G31", "Port of Loading", True), ("H31", "FOB — Synthetic Port", False),
        ("J31", "Sign-Off", True), ("K31", "Pending Approval", False),
    ]:
        c = ws[ref]
        c.value, c.font, c.border = val, (bfont if is_lbl else rfont), grid
        if is_lbl:
            c.fill = soft_lbl
        c.alignment = Alignment(vertical="center")

    widths = {"A": 15, "B": 20, "C": 17, "D": 18, "E": 20, "F": 16, "G": 14, "H": 20, "I": 26, "J": 13, "K": 16}
    for col, w in widths.items():
        ws.column_dimensions[col].width = w

    wb.save(output_path)
