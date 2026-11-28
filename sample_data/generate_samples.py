"""Generate synthetic 1-article, 10-country procurement documents (8 participating)."""

from pathlib import Path
from docx import Document
from fpdf import FPDF
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill

OUTPUT_DIR = Path(__file__).parent
COUNTRIES = ["DE", "AT", "CH", "SI", "HU", "IT", "US", "GB", "IE", "AU"]


def create_py_cost_sheet() -> None:
    wb = Workbook()
    ws = wb.active
    ws.title = "PY_Cost_Sheet"
    ws["A1"], ws["B1"] = "Item Description", "Synthetic Winter Fleece Throw"
    ws["D1"], ws["E1"] = "Theme", "Winter Home"

    py_costs = {"DE": 5.80, "AT": 5.80, "CH": 5.90, "SI": 5.80, "HU": 5.80, "IT": 5.80}
    py_t2 = {
        "DE": (14.99, 12000, "2025-10-05", "2025-08-10", "Belly Band / Sleeve"),
        "AT": (15.99, 4200, "2025-10-05", "2025-08-10", "Belly Band / Sleeve"),
        "CH": (16.99, 3100, "2025-10-05", "2025-08-10", "Belly Band / Sleeve"),
        "SI": (14.99, 1500, "2025-10-05", "2025-08-10", "Belly Band / Sleeve"),
        "HU": (14.99, 2200, "2025-10-05", "2025-08-10", "Belly Band / Sleeve"),
        "IT": (14.99, 2600, "2025-10-05", "2025-08-10", "Belly Band / Sleeve"),
    }
    ws["A3"] = "Table 1: Costs & Pricing by Country"
    ws.append(["Country", "Unit Cost", "Incoterm"])
    for c in COUNTRIES:
        ws.append([c, py_costs.get(c), "FOB" if c in py_costs else None])

    ws.append([])
    ws.append(["Table 2: Retail, Quantities & Dates by Country"])
    ws.append(["Country", "Retail Price", "Quantity", "OSD", "CRD", "Packaging Type"])
    for c in COUNTRIES:
        row_data = py_t2.get(c)
        ws.append([c, *row_data] if row_data else [c, None, None, None, None, None])
    wb.save(OUTPUT_DIR / "PY_Cost_Sheet.xlsx")


def create_commercial_summary_pdf() -> None:
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 10, "BarterIQ Synthetic Commercial Summary (Dummy Data)", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", size=10)
    pdf.cell(0, 8, "Item Description: Synthetic Winter Fleece Throw", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)
    rows = [
        ["Country", "CY Quantity", "On Sale Date", "Retail Price", "Indicative Price"],
        ["1999 DE", "14500", "2026-10-04", "15.99", "6.10"],
        ["6990 AT", "4800", "2026-10-04", "16.99", "6.10"],
        ["8448 CH", "3600", "2026-10-04", "17.99", "6.20"],
        ["3999 SL", "1800", "2026-10-04", "15.99", "6.10"],
        ["1228 HU", "2500", "2026-10-04", "15.99", "6.10"],
        ["4390 IT", "3000", "2026-10-04", "15.99", "6.10"],
        ["GB", "9500", "2026-10-18", "14.99", "6.25"],
        ["IE", "2400", "2026-10-18", "16.99", "6.25"],
    ]
    with pdf.table() as table:
        for row_data in rows:
            row = table.row()
            for cell_value in row_data:
                row.cell(cell_value)
    pdf.output(str(OUTPUT_DIR / "Commercial_Summary.pdf"))


def create_cargo_schedule_excel() -> None:
    wb = Workbook()
    ws = wb.active
    ws.title = "Cargo_Schedule"
    ws.append(["Country", "Item Description", "On Sale Date", "Cargo Ready Date"])
    for country, osd, crd in [
        ("DE", "2026-10-04", "2026-08-05"), ("AT", "2026-10-11", "2026-08-05"),
        ("CH", "2026-10-04", "2026-08-05"), ("SI", "2026-10-04", "2026-08-05"),
        ("HU", "2026-10-04", "2026-08-05"), ("IT", "2026-10-04", "2026-08-05"),
        ("GB", "2026-10-18", "2026-08-19"), ("IE", "2026-10-18", None),
    ]:
        ws.append([country, "Synthetic Winter Fleece Throw", osd, crd])
    wb.save(OUTPUT_DIR / "Cargo_Schedule.xlsx")


def create_product_spec_docx() -> None:
    doc = Document()
    doc.add_heading("BarterIQ Synthetic Product Specification (Dummy Data)", level=1)
    doc.add_paragraph("Article: Synthetic Winter Fleece Throw")
    table = doc.add_table(rows=1, cols=2)
    table.rows[0].cells[0].text, table.rows[0].cells[1].text = "Field", "Value"
    for k, v in [("Brand", "NorthPeak Home"), ("Packaging", "Recycled Belly Band / Sleeve"), ("Theme", "Cosy Winter Living")]:
        c = table.add_row().cells
        c[0].text, c[1].text = k, v
    doc.save(OUTPUT_DIR / "Product_Specification.docx")


def create_cy_cost_sheet_template() -> None:
    wb = Workbook()
    ws = wb.active
    ws.title = "CY_Cost_Sheet"
    fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
    hfont, bfont = Font(color="FFFFFF", bold=True), Font(bold=True)
    ws["A1"], ws["D1"] = "Item Description", "Theme"
    ws["A1"].font, ws["D1"].font = bfont, bfont
    ws["A3"] = "Table 1: Costs & Pricing by Country"
    ws["A3"].font = bfont
    for i, t in enumerate(["Country", "Prev. Unit Cost", "CY Indicative Price", "% +/- Cost vs PY"], 1):
        c = ws.cell(row=4, column=i, value=t)
        c.fill, c.font = fill, hfont
    for idx, ctry in enumerate(COUNTRIES):
        r = 5 + idx
        ws.cell(row=r, column=1, value=ctry)
        ws.cell(row=r, column=4, value=f'=IF(AND(B{r}<>"",C{r}<>""),(C{r}-B{r})/B{r},"")')
    ws["A16"] = "Table 2: Retail, Quantities, Dates & Packaging by Country"
    ws["A16"].font = bfont
    t2 = ["Country", "Prev. Retail Price", "New Retail Price", "Prev. Year Quantity", "New Quantity", "% +/- Qty vs PY", "OSD", "CRD", "Packaging Type"]
    for i, t in enumerate(t2, 1):
        c = ws.cell(row=17, column=i, value=t)
        c.fill, c.font = fill, hfont
    for idx, ctry in enumerate(COUNTRIES):
        r = 18 + idx
        ws.cell(row=r, column=1, value=ctry)
        ws.cell(row=r, column=6, value=f'=IF(AND(D{r}<>"",E{r}<>""),(E{r}-D{r})/D{r},"")')
    ws.cell(row=28, column=1, value="TOTAL").font = bfont
    ws.cell(row=28, column=4, value="=SUM(D18:D27)").font = bfont
    ws.cell(row=28, column=5, value="=SUM(E18:E27)").font = bfont
    ws.cell(row=28, column=6, value='=IF(AND(D28>0,E28>0),(E28-D28)/D28,"")').font = bfont
    ws["A30"], ws["A31"], ws["D31"] = "Article Metadata", "Brand", "Common Packaging"
    ws["A30"].font, ws["A31"].font, ws["D31"].font = bfont, bfont, bfont
    for col in ["A", "B", "C", "D", "E", "F", "G", "H", "I"]:
        ws.column_dimensions[col].width = 20
    wb.save(OUTPUT_DIR / "CY_Cost_Sheet_Template.xlsx")


if __name__ == "__main__":
    create_py_cost_sheet()
    create_commercial_summary_pdf()
    create_cargo_schedule_excel()
    create_product_spec_docx()
    create_cy_cost_sheet_template()
    print(f"Generated 5 synthetic 8-country sample files in {OUTPUT_DIR}")
