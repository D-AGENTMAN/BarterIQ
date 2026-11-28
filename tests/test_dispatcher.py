from pathlib import Path

import pytest

from src.extractors.dispatcher import extract_document

SAMPLE_DIR = Path("sample_data")


def test_dispatcher_routes_excel_pdf_and_word():
    assert extract_document(SAMPLE_DIR / "Cargo_Schedule.xlsx").file_type == "excel"
    assert extract_document(SAMPLE_DIR / "Commercial_Summary.pdf").file_type == "pdf"
    assert extract_document(SAMPLE_DIR / "Product_Specification.docx").file_type == "word"


def test_dispatcher_rejects_unsupported_extension():
    with pytest.raises(ValueError, match="No extractor available"):
        extract_document("notes.txt")
