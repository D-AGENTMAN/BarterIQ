from pathlib import Path

from src.extractors.dispatcher import extract_document
from src.mapping.mapper import map_documents
from src.validation.rules import validate_mapping

SAMPLE_DIR = Path("sample_data")


def test_validation_flags_missing_au_crd_and_optional_ly_fields():
    extracted = {
        "py_cost_sheet": extract_document(SAMPLE_DIR / "PY_Cost_Sheet.xlsx"),
        "commercial_summary": extract_document(SAMPLE_DIR / "Commercial_Summary.pdf"),
        "cargo_schedule": extract_document(SAMPLE_DIR / "Cargo_Schedule.xlsx"),
        "product_spec": extract_document(SAMPLE_DIR / "Product_Specification.docx"),
    }
    mapping = map_documents(extracted)
    report = validate_mapping(mapping)

    errors = [i for i in report.issues if i.severity == "error"]
    infos = [i for i in report.issues if i.severity == "info"]

    # Exactly 1 blocking error: AU's missing CRD in cell H27
    assert len(errors) == 1
    assert errors[0].code == "MISSING_REQUIRED"
    assert errors[0].country == "AU"
    assert errors[0].target_cell == "H27"

    # 3 optional info notices for AU's missing PY history
    assert len(infos) == 3


def test_validation_catches_crd_after_osd():
    extracted = {
        "py_cost_sheet": extract_document(SAMPLE_DIR / "PY_Cost_Sheet.xlsx"),
        "commercial_summary": extract_document(SAMPLE_DIR / "Commercial_Summary.pdf"),
        "cargo_schedule": extract_document(SAMPLE_DIR / "Cargo_Schedule.xlsx"),
        "product_spec": extract_document(SAMPLE_DIR / "Product_Specification.docx"),
    }
    mapping = map_documents(extracted)
    # Deliberately set DE's CRD after its OSD (2026-10-04)
    for f in mapping.fields:
        if f.country == "DE" and f.field_name == "CRD":
            f.extracted_value = "2026-12-01"

    report = validate_mapping(mapping)
    codes = {i.code for i in report.issues}
    assert "CRD_AFTER_OSD" in codes
