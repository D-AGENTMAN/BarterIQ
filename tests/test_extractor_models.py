import pytest
from pydantic import ValidationError

from src.extractors.models import (
    ExtractedDocument,
    ExtractedRow,
    ExtractedTable,
    ExtractedTextBlock,
)


def test_create_extracted_document_with_table_and_text():
    table = ExtractedTable(
        source_file="LY_Grey_Sheet.xlsx",
        location="Sheet: Summary",
        headers=["Item Code", "LY Qty"],
        rows=[ExtractedRow(row_index=2, values={"Item Code": "SKU-001", "LY Qty": 500})],
    )
    text_block = ExtractedTextBlock(
        source_file="Design_Brief.docx",
        location="Paragraph 1",
        text="Brand: ExampleBrand",
    )
    doc = ExtractedDocument(
        source_file="LY_Grey_Sheet.xlsx",
        file_type="excel",
        tables=[table],
        text_blocks=[text_block],
    )

    assert doc.source_file == "LY_Grey_Sheet.xlsx"
    assert len(doc.tables) == 1
    assert doc.tables[0].rows[0].values["LY Qty"] == 500
    assert doc.warnings == []


def test_invalid_file_type_raises_validation_error():
    with pytest.raises(ValidationError):
        ExtractedDocument(source_file="notes.txt", file_type="txt")
