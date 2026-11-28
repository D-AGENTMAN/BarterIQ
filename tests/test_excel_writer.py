from pathlib import Path

from openpyxl import load_workbook

from src.export.excel_writer import populate_cost_sheet
from src.extractors.dispatcher import extract_document
from src.mapping.mapper import map_documents

SAMPLE_DIR = Path("sample_data")


def test_populate_cost_sheet_preserves_formulas_and_untouched_rows(tmp_path: Path):
    extracted = {
        "py_cost_sheet": extract_document(SAMPLE_DIR / "PY_Cost_Sheet.xlsx"),
        "commercial_summary": extract_document(SAMPLE_DIR / "Commercial_Summary.pdf"),
        "cargo_schedule": extract_document(SAMPLE_DIR / "Cargo_Schedule.xlsx"),
        "product_spec": extract_document(SAMPLE_DIR / "Product_Specification.docx"),
    }
    mapping = map_documents(extracted)

    # Simulate human review: manually supply AU's missing CRD and approve all fields
    for f in mapping.fields:
        if f.country == "AU" and f.field_name == "CRD":
            f.approved_value = "2026-09-01"
            f.manually_corrected = True
        if f.approved_value is not None:
            f.approved = True

    output_file = tmp_path / "Completed_CY_Cost_Sheet.xlsx"
    populate_cost_sheet(
        template_path=SAMPLE_DIR / "CY_Cost_Sheet_Template.xlsx",
        output_path=output_file,
        fields=mapping.fields,
    )

    wb = load_workbook(output_file, data_only=False)
    ws = wb["CY_Cost_Sheet"]

    # Approved values written with proper numeric types
    assert ws["B1"].value == "Synthetic Winter Fleece Throw"
    assert ws["E1"].value == "Cosy Winter Living"
    assert ws["B31"].value == "NorthPeak Home"
    assert ws["E18"].value == 14500       # DE New Quantity as real int
    assert ws["C18"].value == 15.99       # DE New Retail Price as real float
    assert ws["H27"].value == "2026-09-01"  # Manually supplied AU CRD

    # Live Excel formulas 100% preserved
    assert ws["D5"].value.startswith("=IF(")
    assert ws["F18"].value.startswith("=IF(")
    assert ws["E28"].value == "=SUM(E18:E27)"

    # Non-participating countries (e.g., AT on row 19, US on row 24) untouched
    assert ws["E19"].value is None
    assert ws["E24"].value is None
    wb.close()
