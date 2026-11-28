from typing import Any, Literal

from pydantic import BaseModel, Field


class MappedField(BaseModel):
    """A single destination cell value with full source traceability and review state."""

    field_name: str
    scope: Literal["article", "country"]
    country: str | None = None
    target_sheet: str
    target_cell: str  # e.g., "B1", "E18", "H27"
    extracted_value: Any = None
    source_doc_key: str  # e.g., "commercial_summary", "cargo_schedule", "product_spec", "py_cost_sheet"
    source_file: str | None = None
    source_location: str | None = None  # e.g., "Page 1, Table 1, Row 1"
    required: bool = True
    status: Literal["mapped", "missing", "optional_missing", "conflict", "unmatched"] = "mapped"
    notes: str = ""
    # Fields ready for Milestone 6 (Human Review)
    approved_value: Any = None
    manually_corrected: bool = False
    approved: bool = False


class MappingResult(BaseModel):
    """Complete mapping output for one article across its participating countries."""

    participating_countries: list[str] = Field(default_factory=list)
    unmatched_countries: list[str] = Field(default_factory=list)
    fields: list[MappedField] = Field(default_factory=list)
