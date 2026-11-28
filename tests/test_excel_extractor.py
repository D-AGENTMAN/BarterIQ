from pathlib import Path
from src.extractors.excel_extractor import extract_excel

SAMPLE_DIR = Path("sample_data")


def test_extract_cargo_schedule_excel():
    doc = extract_excel(SAMPLE_DIR / "Cargo_Schedule.xlsx")
    assert doc.file_type == "excel"
    by_country = {r.values["Country"]: r.values for r in doc.tables[0].rows}
    assert len(by_country) == 8
    assert by_country["DE"]["Cargo Ready Date"] == "2026-08-05"
    assert by_country["IE"]["Cargo Ready Date"] is None


def test_extract_py_cost_sheet_multi_table():
    doc = extract_excel(SAMPLE_DIR / "PY_Cost_Sheet.xlsx")
    assert doc.file_type == "excel"
    assert len(doc.tables) == 2
    t2_by_country = {r.values["Country"]: r.values for r in doc.tables[1].rows}
    assert t2_by_country["DE"]["Quantity"] == 12000
    assert t2_by_country["AU"]["Quantity"] is None
