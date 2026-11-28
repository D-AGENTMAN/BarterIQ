from pathlib import Path

from src.extractors.dispatcher import extract_document
from src.mapping.mapper import map_documents, normalize_country

SAMPLE_DIR = Path("sample_data")


def test_normalize_country_handles_prefixes_colons_and_aliases():
    aliases = {"SL": "SI", "AUS": "AU", "GERMANY": "DE"}
    assert normalize_country("1999 DE", aliases) == "DE"
    assert normalize_country("3999 SL", aliases) == "SI"
    assert normalize_country("DE:", aliases) == "DE"
    assert normalize_country("Germany", aliases) == "DE"
    assert normalize_country("AUS", aliases) == "AU"


def test_map_documents_end_to_end_on_synthetic_samples():
    extracted = {
        "py_cost_sheet": extract_document(SAMPLE_DIR / "PY_Cost_Sheet.xlsx"),
        "commercial_summary": extract_document(SAMPLE_DIR / "Commercial_Summary.pdf"),
        "cargo_schedule": extract_document(SAMPLE_DIR / "Cargo_Schedule.xlsx"),
        "product_spec": extract_document(SAMPLE_DIR / "Product_Specification.docx"),
    }

    result = map_documents(extracted)

    # Only DE and AU participated; other 8 countries must not be mapped
    assert result.participating_countries == ["DE", "AU"]
    assert result.unmatched_countries == []

    by_cell = {f.target_cell: f for f in result.fields}

    # Article-level fields
    assert by_cell["B1"].extracted_value == "Synthetic Winter Fleece Throw"
    assert by_cell["E1"].extracted_value == "Cosy Winter Living"
    assert by_cell["B31"].extracted_value == "NorthPeak Home"

    # DE (index 0 -> Table 1 row 5, Table 2 row 18)
    assert by_cell["B5"].extracted_value == 5.8
    assert by_cell["E18"].extracted_value == "14500"
    assert by_cell["H18"].extracted_value == "2026-08-05"
    assert by_cell["I18"].extracted_value == "Recycled Belly Band / Sleeve"

    # AU (index 9 -> Table 1 row 14, Table 2 row 27)
    assert by_cell["B14"].status == "optional_missing"  # New country, no PY history
    assert by_cell["E27"].extracted_value == "8000"
    assert by_cell["H27"].status == "missing"  # Intentionally missing CRD in Cargo Schedule
    assert by_cell["H27"].extracted_value is None
