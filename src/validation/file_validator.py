from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class DocumentSlot:
    key: str
    label: str
    purpose: str
    allowed_extensions: tuple[str, ...]


# Five required MVP documents.
# Source formats for Commercial Summary, Cargo Schedule, and Product Specification allow Excel/PDF/Word
# until real sample documents confirm their exact formats.
DOCUMENT_SLOTS: tuple[DocumentSlot, ...] = (
    DocumentSlot(
        key="py_cost_sheet",
        label="Prior Year Cost Sheet (PY)",
        purpose="Historical procurement data used to populate PY fields",
        allowed_extensions=(".xlsx", ".xls"),
    ),
    DocumentSlot(
        key="commercial_summary",
        label="Commercial Summary",
        purpose="Current-year quantity, On Sale Date (OSD), Retail & Indicative Price",
        allowed_extensions=(".xlsx", ".xls", ".pdf", ".docx"),
    ),
    DocumentSlot(
        key="cargo_schedule",
        label="Cargo Schedule",
        purpose="Source for Cargo Ready Date (CRD)",
        allowed_extensions=(".xlsx", ".xls", ".pdf", ".docx"),
    ),
    DocumentSlot(
        key="product_spec",
        label="Product Specification",
        purpose="Source for Brand, Packaging, and Theme",
        allowed_extensions=(".xlsx", ".xls", ".pdf", ".docx"),
    ),
    DocumentSlot(
        key="cy_cost_sheet",
        label="Current Year Cost Sheet Template (CY)",
        purpose="Destination Excel template to be populated",
        allowed_extensions=(".xlsx",),
    ),
)


def validate_file(
    filename: str,
    size_bytes: int,
    allowed_extensions: tuple[str, ...],
) -> tuple[bool, str]:
    """Validate an uploaded file's size and extension.

    Returns a (is_valid, message) tuple.
    """
    if size_bytes <= 0:
        return False, "File is empty (0 bytes). Please upload a valid document."

    extension = Path(filename).suffix.lower()
    if extension not in allowed_extensions:
        allowed_list = ", ".join(allowed_extensions)
        return (
            False,
            f"Unsupported file type '{extension or 'none'}'. Allowed: {allowed_list}",
        )

    return True, "File type and size are valid."
