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
    assert result.participating_countries == ["DE", "AT", "CH", "SI", "HU", "IT", "GB", "IE"]
    assert result.unmatched_countries == []

    by_cell = {f.target_cell: f for f in result.fields}
    assert by_cell["E18"].extracted_value == "14500"      # DE New Quantity
    assert by_cell["E21"].extracted_value == "1800"       # SI (normalized from 3999 SL)
    assert by_cell["B12"].status == "optional_missing"    # GB new this year
    assert by_cell["H26"].status == "missing"             # IE missing CRD
