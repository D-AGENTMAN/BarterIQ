from pathlib import Path
from typing import Any

from openpyxl import load_workbook

from src.extractors.models import (
    ExtractedDocument,
    ExtractedRow,
    ExtractedTable,
    ExtractedTextBlock,
)


def _is_empty_cell(value: Any) -> bool:
    return value is None or (isinstance(value, str) and value.strip() == "")


def _non_empty_values(row: tuple[Any, ...]) -> list[Any]:
    return [cell for cell in row if not _is_empty_cell(cell)]


def _split_into_blocks(
    numbered_rows: list[tuple[int, tuple[Any, ...]]]
) -> list[list[tuple[int, tuple[Any, ...]]]]:
    """Group consecutive non-empty rows into blocks separated by blank rows."""
    blocks: list[list[tuple[int, tuple[Any, ...]]]] = []
    current_block: list[tuple[int, tuple[Any, ...]]] = []

    for row_num, row_values in numbered_rows:
        if not _non_empty_values(row_values):
            if current_block:
                blocks.append(current_block)
                current_block = []
        else:
            current_block.append((row_num, row_values))

    if current_block:
        blocks.append(current_block)

    return blocks


def extract_excel(file_path: str | Path) -> ExtractedDocument:
    """Extract tables and text blocks from an Excel (.xlsx) workbook."""
    path = Path(file_path)
    doc = ExtractedDocument(source_file=path.name, file_type="excel")

    workbook = load_workbook(filename=path, data_only=True)
    try:
        for sheet_name in workbook.sheetnames:
            sheet = workbook[sheet_name]
            numbered_rows = list(enumerate(sheet.iter_rows(values_only=True), start=1))
            blocks = _split_into_blocks(numbered_rows)

            if not blocks:
                doc.warnings.append(f"Sheet '{sheet_name}' is empty.")
                continue

            for block in blocks:
                # Single-row block -> capture as a text block (e.g., article header banner)
                if len(block) == 1:
                    row_num, row_values = block[0]
                    parts = [str(v).strip() for v in _non_empty_values(row_values)]
                    doc.text_blocks.append(
                        ExtractedTextBlock(
                            source_file=path.name,
                            location=f"Sheet: {sheet_name}, Row {row_num}",
                            text=" | ".join(parts),
                        )
                    )
                    continue

                # Multi-row block -> check if row 0 is a 1-cell section title above headers
                section_title = None
                if (
                    len(_non_empty_values(block[0][1])) == 1
                    and len(block) >= 2
                    and len(_non_empty_values(block[1][1])) >= 2
                ):
                    section_title = str(_non_empty_values(block[0][1])[0]).strip()
                    header_row = block[1][1]
                    data_rows = block[2:]
                else:
                    header_row = block[0][1]
                    data_rows = block[1:]

                # Build clean headers up to the rightmost non-empty header cell
                last_header_idx = max(
                    (i for i, v in enumerate(header_row) if not _is_empty_cell(v)),
                    default=-1,
                )
                headers = [
                    str(header_row[i]).strip()
                    if not _is_empty_cell(header_row[i])
                    else f"Column_{i + 1}"
                    for i in range(last_header_idx + 1)
                ]

                extracted_rows: list[ExtractedRow] = []
                for row_num, row_values in data_rows:
                    row_dict = {
                        header: (row_values[i] if i < len(row_values) else None)
                        for i, header in enumerate(headers)
                    }
                    extracted_rows.append(ExtractedRow(row_index=row_num, values=row_dict))

                location = (
                    f"Sheet: {sheet_name} | {section_title}"
                    if section_title
                    else f"Sheet: {sheet_name}"
                )
                doc.tables.append(
                    ExtractedTable(
                        source_file=path.name,
                        location=location,
                        headers=headers,
                        rows=extracted_rows,
                    )
                )
    finally:
        workbook.close()

    return doc
