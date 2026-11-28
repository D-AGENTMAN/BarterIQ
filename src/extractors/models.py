from typing import Any, Literal

from pydantic import BaseModel, Field


class ExtractedRow(BaseModel):
    """A single data row inside an extracted table, preserving its row position."""

    row_index: int
    values: dict[str, Any]


class ExtractedTable(BaseModel):
    """A structured table extracted from an Excel sheet, PDF page, or Word doc."""

    source_file: str
    location: str  # e.g., "Sheet: Summary", "Page 1, Table 1", "Word Table 1"
    headers: list[str]
    rows: list[ExtractedRow] = Field(default_factory=list)


class ExtractedTextBlock(BaseModel):
    """A block of unstructured text (e.g., a PDF page or Word paragraph)."""

    source_file: str
    location: str  # e.g., "Page 1", "Paragraph 3"
    text: str


class ExtractedDocument(BaseModel):
    """Standardized output returned by every BarterIQ document extractor."""

    source_file: str
    file_type: Literal["excel", "pdf", "word"]
    tables: list[ExtractedTable] = Field(default_factory=list)
    text_blocks: list[ExtractedTextBlock] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
