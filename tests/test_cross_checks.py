from pathlib import Path
from src.extractors.dispatcher import extract_document
from src.mapping.mapper import map_documents
from src.validation.cross_checks import apply_cross_document_checks
from src.validation.rules import validate_mapping

SAMPLE_DIR = Path("sample_data")


def test_cross_check_flags_at_osd_conflict():
    extracted = {
        "py_cost_sheet": extract_document(SAMPLE_DIR / "PY_Cost_Sheet.xlsx"),
        "commercial_summary": extract_document(SAMPLE_DIR / "Commercial_Summary.pdf"),
        "cargo_schedule": extract_document(SAMPLE_DIR / "Cargo_Schedule.xlsx"),
        "product_spec": extract_document(SAMPLE_DIR / "Product_Specification.docx"),
    }
    mapping = map_documents(extracted)
    apply_cross_document_checks(mapping, extracted)
    report = validate_mapping(mapping)

    conflicts = [i for i in report.issues if i.code == "CONFLICT"]
    assert len(conflicts) == 1
    assert conflicts[0].country == "AT"
    assert "2026-10-04" in conflicts[0].message
    assert "2026-10-11" in conflicts[0].message
