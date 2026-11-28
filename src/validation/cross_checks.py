import json
from pathlib import Path

from src.extractors.models import ExtractedDocument
from src.mapping.models import MappingResult
from src.mapping.normalizer import find_country_value
from src.validation.rules import parse_date


def apply_cross_document_checks(
    mapping: MappingResult,
    extracted_docs: dict[str, ExtractedDocument],
    config_path: str | Path = "config/cost_sheet_mapping.json",
) -> None:
    """Flag conflicts when Commercial Summary and Cargo Schedule disagree on OSD."""
    cargo_doc = extracted_docs.get("cargo_schedule")
    if cargo_doc is None:
        return

    cfg = json.loads(Path(config_path).read_text())
    aliases = cfg.get("country_aliases", {})

    for field in mapping.fields:
        if field.field_name != "OSD" or not field.country or field.extracted_value is None:
            continue

        cargo_osd, cargo_loc = find_country_value(
            doc=cargo_doc,
            country=field.country,
            source_columns=["On Sale Date", "OSD", "On Sale Date (OSD)"],
            aliases=aliases,
        )
        if cargo_osd is None:
            continue

        d1, d2 = parse_date(field.extracted_value), parse_date(cargo_osd)
        if d1 and d2 and d1 != d2:
            field.status = "conflict"
            field.notes = (
                f"OSD conflict for {field.country}: {field.source_file} has '{d1}' "
                f"vs {cargo_doc.source_file} ({cargo_loc}) has '{d2}'."
            )
