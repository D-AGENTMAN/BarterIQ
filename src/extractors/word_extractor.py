from pathlib import Path

from docx import Document

from src.extractors.models import (
    ExtractedDocument,
    ExtractedRow,
    ExtractedTable,
    ExtractedTextBlock,
)


def extract_word(file_path: str | Path) -> ExtractedDocument:
    """Extract paragraphs and tables from a Word (.docx) file."""
    path = Path(file_path)
    doc = ExtractedDocument(source_file=path.name, file_type="word")
    word_doc = Document(path)

    for idx, paragraph in enumerate(word_doc.paragraphs, start=1):
        text = paragraph.text.strip()
        if text:
            doc.text_blocks.append(
                ExtractedTextBlock(
                    source_file=path.name,
                    location=f"Paragraph {idx}",
                    text=text,
                )
            )

    for table_idx, table in enumerate(word_doc.tables, start=1):
        if len(table.rows) < 2:
            continue

        headers = [
            cell.text.strip() or f"Column_{i + 1}"
            for i, cell in enumerate(table.rows[0].cells)
        ]
        extracted_rows: list[ExtractedRow] = []
        for row_idx, row in enumerate(table.rows[1:], start=1):
            row_dict = {
                header: (row.cells[i].text.strip() or None if i < len(row.cells) else None)
                for i, header in enumerate(headers)
            }
            extracted_rows.append(ExtractedRow(row_index=row_idx, values=row_dict))

        doc.tables.append(
            ExtractedTable(
                source_file=path.name,
                location=f"Word Table {table_idx}",
                headers=headers,
                rows=extracted_rows,
            )
        )

    if not doc.text_blocks and not doc.tables:
        doc.warnings.append("Word document contains no readable paragraphs or tables.")

    return doc
