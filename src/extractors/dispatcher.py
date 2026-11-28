from pathlib import Path

from src.extractors.excel_extractor import extract_excel
from src.extractors.models import ExtractedDocument
from src.extractors.pdf_extractor import extract_pdf
from src.extractors.word_extractor import extract_word

EXTRACTORS = {
    ".xlsx": extract_excel,
    ".pdf": extract_pdf,
    ".docx": extract_word,
}


def extract_document(file_path: str | Path) -> ExtractedDocument:
    """Route a document to the appropriate extractor based on its file extension."""
    path = Path(file_path)
    extension = path.suffix.lower()

    extractor = EXTRACTORS.get(extension)
    if extractor is None:
        supported = ", ".join(EXTRACTORS.keys())
        raise ValueError(
            f"No extractor available for '{extension or 'none'}'. Supported: {supported}"
        )

    return extractor(path)
