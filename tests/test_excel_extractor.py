from pathlib import Path

from src.extractors.excel_extractor import extract_excel

SAMPLE_DIR = Path("sample_data")


def test_extract_cargo_schedule_excel():
    doc = extract_excel(SAMPLE_DIR / "Cargo_Schedule.xlsx")

    assert doc.file_type == "excel"
    assert len(doc.tables) == 1
    table = doc.tables[0]
    assert table.headers == ["Country", "Item Description", "Cargo Ready Date"]
    assert len(table.rows) == 2

    de_row = table.rows[0]
    au_row = table.rows[1]
    assert de_row.values["Country"] == "DE"
    assert de_row.values["Cargo Ready Date"] == "2026-08-05"
    assert au_row.values["Country"] == "AU"
    assert au_row.values["Cargo Ready Date"] is None  # Intentionally missing CRD


def test_extract_py_cost_sheet_multi_table():
    doc = extract_excel(SAMPLE_DIR / "PY_Cost_Sheet.xlsx")

    assert doc.file_type == "excel"
    assert len(doc.text_blocks) == 1
    assert "Synthetic Winter Fleece Throw" in doc.text_blocks[0].text

    assert len(doc.tables) == 2
    assert "Table 1" in doc.tables[0].location
    assert "Table 2" in doc.tables[1].location

    # Verify DE has LY data while AU is blank
    t2_by_country = {r.values["Country"]: r.values for r in doc.tables[1].rows}
    assert t2_by_country["DE"]["Quantity"] == 12000
    assert t2_by_country["AU"]["Quantity"] is None
