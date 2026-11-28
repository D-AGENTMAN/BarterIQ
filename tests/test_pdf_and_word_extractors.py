from pathlib import Path
from src.extractors.pdf_extractor import extract_pdf
from src.extractors.word_extractor import extract_word

SAMPLE_DIR = Path("sample_data")


def test_extract_commercial_summary_pdf():
    doc = extract_pdf(SAMPLE_DIR / "Commercial_Summary.pdf")
    assert doc.file_type == "pdf"
    rows_by_country = {r.values["Country"]: r.values for r in doc.tables[0].rows}
    assert len(rows_by_country) == 8
    assert rows_by_country["1999 DE"]["CY Quantity"] == "14500"
    assert rows_by_country["3999 SL"]["CY Quantity"] == "1800"
    assert rows_by_country["GB"]["Retail Price"] == "14.99"


def test_extract_product_spec_word():
    doc = extract_word(SAMPLE_DIR / "Product_Specification.docx")
    assert doc.file_type == "word"
    fields = {r.values["Field"]: r.values["Value"] for r in doc.tables[0].rows}
    assert fields["Brand"] == "NorthPeak Home"
    assert fields["Packaging"] == "Recycled Belly Band / Sleeve"
    assert fields["Theme"] == "Cosy Winter Living"
