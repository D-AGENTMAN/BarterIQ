from pathlib import Path

from src.extractors.pdf_extractor import extract_pdf
from src.extractors.word_extractor import extract_word

SAMPLE_DIR = Path("sample_data")


def test_extract_commercial_summary_pdf():
    doc = extract_pdf(SAMPLE_DIR / "Commercial_Summary.pdf")

    assert doc.file_type == "pdf"
    assert len(doc.text_blocks) == 1
    assert "Synthetic Winter Fleece Throw" in doc.text_blocks[0].text

    assert len(doc.tables) == 1
    table = doc.tables[0]
    assert table.location == "Page 1, Table 1"
    assert table.headers == [
        "Country",
        "CY Quantity",
        "On Sale Date",
        "Retail Price",
        "Indicative Price",
    ]
    rows_by_country = {r.values["Country"]: r.values for r in table.rows}
    assert rows_by_country["DE"]["CY Quantity"] == "14500"
    assert rows_by_country["AU"]["Retail Price"] == "19.99"


def test_extract_product_spec_word():
    doc = extract_word(SAMPLE_DIR / "Product_Specification.docx")

    assert doc.file_type == "word"
    assert len(doc.text_blocks) >= 2
    assert len(doc.tables) == 1

    fields = {r.values["Field"]: r.values["Value"] for r in doc.tables[0].rows}
    assert fields["Brand"] == "NorthPeak Home"
    assert fields["Packaging"] == "Recycled Belly Band / Sleeve"
    assert fields["Theme"] == "Cosy Winter Living"
