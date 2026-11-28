import re
from typing import Any

from src.extractors.models import ExtractedDocument


def is_empty(value: Any) -> bool:
    return value is None or (isinstance(value, str) and value.strip() == "")


def normalize_country(raw_value: Any, aliases: dict[str, str]) -> str | None:
    """Normalize country labels like '1999 DE', '3999 SL', 'DE:', or 'Germany'."""
    if is_empty(raw_value):
        return None
    cleaned = str(raw_value).strip().rstrip(":").strip()
    cleaned = re.sub(r"^\d+\s+", "", cleaned).strip().upper()
    return aliases.get(cleaned, cleaned)


def find_key_value(doc: ExtractedDocument, key_name: str) -> tuple[Any, str | None]:
    """Find an article-level key/value in 2-column tables or 'Key: Value' text lines."""
    target = key_name.strip().lower()

    for table in doc.tables:
        if len(table.headers) == 2:
            k_col, v_col = table.headers[0], table.headers[1]
            for row in table.rows:
                raw_k = row.values.get(k_col)
                if not is_empty(raw_k) and str(raw_k).strip().lower() == target:
                    val = row.values.get(v_col)
                    if not is_empty(val):
                        return val, f"{table.location}, Row {row.row_index}"

    for block in doc.text_blocks:
        for line in block.text.splitlines():
            if ":" not in line:
                continue
            label, value = line.split(":", 1)
            if label.strip().lower() == target and value.strip():
                return value.strip(), block.location

    return None, None


def find_country_value(
    doc: ExtractedDocument,
    country: str,
    source_columns: list[str],
    aliases: dict[str, str],
    table_hint: str | None = None,
) -> tuple[Any, str | None]:
    """Find a country-level value matching any configured column alias."""
    wanted = {col.strip().lower() for col in source_columns}

    for table in doc.tables:
        if table_hint and table_hint.lower() not in table.location.lower():
            continue
        c_col = next((h for h in table.headers if h.strip().lower() in {"country", "country specific version"}), None)
        v_col = next((h for h in table.headers if h.strip().lower() in wanted), None)
        if not c_col or not v_col:
            continue
        for row in table.rows:
            if normalize_country(row.values.get(c_col), aliases) == country:
                val = row.values.get(v_col)
                return (None if is_empty(val) else val), f"{table.location}, Row {row.row_index}"

    return None, None
