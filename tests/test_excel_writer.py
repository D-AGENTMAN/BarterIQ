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
    for f in mapping.fields:
        if f.country == "IE" and f.field_name == "CRD":
            f.approved_value = "2026-08-19"
            f.manually_corrected = True
        if f.approved_value is not None:
            f.approved = True

    output_file = tmp_path / "Completed_CY_Cost_Sheet.xlsx"
    populate_cost_sheet(SAMPLE_DIR / "CY_Cost_Sheet_Template.xlsx", output_file, mapping.fields)

    wb = load_workbook(output_file, data_only=False)
    ws = wb["CY_Cost_Sheet"]
    assert ws["E18"].value == 14500       # DE
    assert ws["E21"].value == 1800        # SI (from 3999 SL)
    assert ws["H26"].value == "2026-08-19"  # Manually approved IE CRD
    assert ws["E28"].value == "=SUM(E18:E27)"
    assert ws["E24"].value is None        # US untouched
    assert ws["E27"].value is None        # AU untouched
    wb.close()
