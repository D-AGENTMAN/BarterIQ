from pathlib import Path
from src.extractors.dispatcher import extract_document
from src.mapping.mapper import map_documents
from src.validation.rules import validate_mapping

SAMPLE_DIR = Path("sample_data")


def test_validation_flags_missing_ie_crd_and_optional_py_fields():
    extracted = {
        "py_cost_sheet": extract_document(SAMPLE_DIR / "PY_Cost_Sheet.xlsx"),
        "commercial_summary": extract_document(SAMPLE_DIR / "Commercial_Summary.pdf"),
        "cargo_schedule": extract_document(SAMPLE_DIR / "Cargo_Schedule.xlsx"),
        "product_spec": extract_document(SAMPLE_DIR / "Product_Specification.docx"),
    }
    report = validate_mapping(map_documents(extracted))
    errors = [i for i in report.issues if i.severity == "error"]
    infos = [i for i in report.issues if i.severity == "info"]

    assert len(errors) == 1
    assert errors[0].code == "MISSING_REQUIRED"
    assert errors[0].country == "IE"
    assert errors[0].target_cell == "H26"
    assert len(infos) == 6  # 3 optional PY fields each for new countries GB and IE


def test_validation_catches_crd_after_osd():
    extracted = {
        "py_cost_sheet": extract_document(SAMPLE_DIR / "PY_Cost_Sheet.xlsx"),
        "commercial_summary": extract_document(SAMPLE_DIR / "Commercial_Summary.pdf"),
        "cargo_schedule": extract_document(SAMPLE_DIR / "Cargo_Schedule.xlsx"),
        "product_spec": extract_document(SAMPLE_DIR / "Product_Specification.docx"),
    }
    mapping = map_documents(extracted)
    for f in mapping.fields:
        if f.country == "DE" and f.field_name == "CRD":
            f.extracted_value = "2026-12-01"
    assert "CRD_AFTER_OSD" in {i.code for i in validate_mapping(mapping).issues}
