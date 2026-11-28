from pathlib import Path

import pdfplumber

from src.extractors.models import (
    ExtractedDocument,
    ExtractedRow,
    ExtractedTable,
    ExtractedTextBlock,
)


def _clean_cell(value: str | None) -> str | None:
    if value is None:
        return None
    cleaned = " ".join(value.split())
    return cleaned if cleaned else None


def extract_pdf(file_path: str | Path) -> ExtractedDocument:
    """Extract text blocks and tables from a PDF file using pdfplumber."""
    path = Path(file_path)
    doc = ExtractedDocument(source_file=path.name, file_type="pdf")

    with pdfplumber.open(path) as pdf:
        if not pdf.pages:
            doc.warnings.append("PDF has 0 pages.")
            return doc

        for page_num, page in enumerate(pdf.pages, start=1):
            text = (page.extract_text() or "").strip()
            if text:
                doc.text_blocks.append(
                    ExtractedTextBlock(
                        source_file=path.name,
                        location=f"Page {page_num}",
                        text=text,
                    )
                )
            else:
                doc.warnings.append(
                    f"Page {page_num} contains no selectable text (it may be a scanned image)."
                )

            raw_tables = page.extract_tables() or []
            for table_idx, raw_table in enumerate(raw_tables, start=1):
                if len(raw_table) < 2:
                    continue

                headers = [
                    _clean_cell(cell) or f"Column_{i + 1}"
                    for i, cell in enumerate(raw_table[0])
                ]
                extracted_rows: list[ExtractedRow] = []
                for row_idx, raw_row in enumerate(raw_table[1:], start=1):
                    row_dict = {
                        header: (_clean_cell(raw_row[i]) if i < len(raw_row) else None)
                        for i, header in enumerate(headers)
                    }
                    extracted_rows.append(ExtractedRow(row_index=row_idx, values=row_dict))

                doc.tables.append(
                    ExtractedTable(
                        source_file=path.name,
                        location=f"Page {page_num}, Table {table_idx}",
                        headers=headers,
                        rows=extracted_rows,
                    )
                )

    return doc
