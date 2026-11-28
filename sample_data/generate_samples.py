"""Generate synthetic 1-article, 10-country procurement documents for BarterIQ testing."""

from pathlib import Path

from docx import Document
from fpdf import FPDF
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill

OUTPUT_DIR = Path(__file__).parent
COUNTRIES = ["DE", "AT", "CH", "SI", "HU", "IT", "US", "GB", "IE", "AU"]


def create_py_cost_sheet() -> None:
    """Synthetic Prior Year Cost Sheet where only DE participated last year."""
    wb = Workbook()
    ws = wb.active
    ws.title = "PY_Cost_Sheet"

    ws["A1"], ws["B1"] = "Item Description", "Synthetic Winter Fleece Throw"
    ws["D1"], ws["E1"] = "Theme", "Winter Home"

    ws["A3"] = "Table 1: Costs & Pricing by Country"
    ws.append(["Country", "Unit Cost", "Incoterm"])
    for country in COUNTRIES:
        if country == "DE":
            ws.append(["DE", 5.80, "FOB"])
        else:
            ws.append([country, None, None])

    ws.append([])
    ws.append(["Table 2: Retail, Quantities & Dates by Country"])
    ws.append(["Country", "Retail Price", "Quantity", "OSD", "CRD", "Packaging Type"])
    for country in COUNTRIES:
        if country == "DE":
            ws.append(["DE", 14.99, 12000, "2025-10-05", "2025-08-10", "Belly Band / Sleeve"])
        else:
            ws.append([country, None, None, None, None, None])

    wb.save(OUTPUT_DIR / "PY_Cost_Sheet.xlsx")


def create_commercial_summary_pdf() -> None:
    """Synthetic Commercial Summary PDF with CY figures for participating countries (DE, AU)."""
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 10, "BarterIQ Synthetic Commercial Summary (Dummy Data)", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", size=10)
    pdf.cell(0, 8, "Item Description: Synthetic Winter Fleece Throw", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    rows = [
        ["Country", "CY Quantity", "On Sale Date", "Retail Price", "Indicative Price"],
        ["DE", "14500", "2026-10-04", "15.99", "6.10"],
        ["AU", "8000", "2026-11-01", "19.99", "6.35"],
    ]

    with pdf.table() as table:
        for row_data in rows:
            row = table.row()
            for cell_value in row_data:
                row.cell(cell_value)

    pdf.output(str(OUTPUT_DIR / "Commercial_Summary.pdf"))


def create_cargo_schedule_excel() -> None:
    """Synthetic Cargo Schedule Excel with CRD per country (AU intentionally left blank)."""
    wb = Workbook()
    ws = wb.active
    ws.title = "Cargo_Schedule"

    ws.append(["Country", "Item Description", "Cargo Ready Date"])
    ws.append(["DE", "Synthetic Winter Fleece Throw", "2026-08-05"])
    ws.append(["AU", "Synthetic Winter Fleece Throw", None])  # Intentionally missing CRD

    wb.save(OUTPUT_DIR / "Cargo_Schedule.xlsx")


def create_product_spec_docx() -> None:
    """Synthetic Product Specification Word doc with common Brand, Packaging, and Theme."""
    doc = Document()
    doc.add_heading("BarterIQ Synthetic Product Specification (Dummy Data)", level=1)
    doc.add_paragraph("Article: Synthetic Winter Fleece Throw")

    table = doc.add_table(rows=1, cols=2)
    table.rows[0].cells[0].text = "Field"
    table.rows[0].cells[1].text = "Value"

    common_fields = [
        ("Brand", "NorthPeak Home"),
        ("Packaging", "Recycled Belly Band / Sleeve"),
        ("Theme", "Cosy Winter Living"),
    ]
    for field_name, value in common_fields:
        row_cells = table.add_row().cells
        row_cells[0].text = field_name
        row_cells[1].text = value

    doc.add_paragraph("Note: Brand, Packaging, and Theme apply across all participating countries.")
    doc.save(OUTPUT_DIR / "Product_Specification.docx")


def create_cy_cost_sheet_template() -> None:
    """Synthetic blank Current Year Cost Sheet template with 10 country rows and live formulas."""
    wb = Workbook()
    ws = wb.active
    ws.title = "CY_Cost_Sheet"

    header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
    header_font = Font(color="FFFFFF", bold=True)
    bold_font = Font(bold=True)

    # Article-level header block
    ws["A1"], ws["B1"] = "Item Description", None
    ws["D1"], ws["E1"] = "Theme", None
    ws["A1"].font = bold_font
    ws["D1"].font = bold_font

    # Table 1: Costs & Pricing by Country (Header on row 4, countries on rows 5-14)
    ws["A3"] = "Table 1: Costs & Pricing by Country"
    ws["A3"].font = bold_font
    t1_headers = ["Country", "Prev. Unit Cost", "CY Indicative Price", "% +/- Cost vs PY"]
    for col_idx, text in enumerate(t1_headers, start=1):
        cell = ws.cell(row=4, column=col_idx, value=text)
        cell.fill = header_fill
        cell.font = header_font

    for offset, country in enumerate(COUNTRIES):
        r = 5 + offset
        ws.cell(row=r, column=1, value=country)
        ws.cell(row=r, column=4, value=f'=IF(AND(B{r}<>"",C{r}<>""),(C{r}-B{r})/B{r},"")')

    # Table 2: Retail, Quantities, Dates & Packaging (Header on row 17, countries on rows 18-27)
    ws["A16"] = "Table 2: Retail, Quantities, Dates & Packaging by Country"
    ws["A16"].font = bold_font
    t2_headers = [
        "Country",
        "Prev. Retail Price",
        "New Retail Price",
        "Prev. Year Quantity",
        "New Quantity",
        "% +/- Qty vs PY",
        "OSD",
        "CRD",
        "Packaging Type",
    ]
    for col_idx, text in enumerate(t2_headers, start=1):
        cell = ws.cell(row=17, column=col_idx, value=text)
        cell.fill = header_fill
        cell.font = header_font

    for offset, country in enumerate(COUNTRIES):
        r = 18 + offset
        ws.cell(row=r, column=1, value=country)
        ws.cell(row=r, column=6, value=f'=IF(AND(D{r}<>"",E{r}<>""),(E{r}-D{r})/D{r},"")')

    # TOTAL summary row on row 28
    ws.cell(row=28, column=1, value="TOTAL").font = bold_font
    ws.cell(row=28, column=4, value="=SUM(D18:D27)").font = bold_font
    ws.cell(row=28, column=5, value="=SUM(E18:E27)").font = bold_font
    ws.cell(row=28, column=6, value='=IF(AND(D28>0,E28>0),(E28-D28)/D28,"")').font = bold_font

    # Bottom article metadata strip
    ws["A30"] = "Article Metadata"
    ws["A30"].font = bold_font
    ws["A31"], ws["B31"] = "Brand", None
    ws["D31"], ws["E31"] = "Common Packaging", None
    ws["A31"].font = bold_font
    ws["D31"].font = bold_font

    # Set clean column widths
    for col_letter in ["A", "B", "C", "D", "E", "F", "G", "H", "I"]:
        ws.column_dimensions[col_letter].width = 20

    wb.save(OUTPUT_DIR / "CY_Cost_Sheet_Template.xlsx")


if __name__ == "__main__":
    create_py_cost_sheet()
    create_commercial_summary_pdf()
    create_cargo_schedule_excel()
    create_product_spec_docx()
    create_cy_cost_sheet_template()
    print(f"Generated 5 synthetic sample files in {OUTPUT_DIR}")
