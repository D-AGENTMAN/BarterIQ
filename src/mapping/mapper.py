import json
from pathlib import Path

from src.extractors.models import ExtractedDocument
from src.mapping.models import MappedField, MappingResult
from src.mapping.normalizer import find_country_value, find_key_value, normalize_country


def detect_participating_countries(
    commercial_summary: ExtractedDocument, valid_countries: list[str], aliases: dict[str, str]
) -> tuple[list[str], list[str]]:
    found: set[str] = set()
    unmatched: list[str] = []
    for table in commercial_summary.tables:
        c_col = next((h for h in table.headers if h.strip().lower() in {"country", "country specific version"}), None)
        if not c_col:
            continue
        for row in table.rows:
            code = normalize_country(row.values.get(c_col), aliases)
            if not code:
                continue
            if code in valid_countries:
                found.add(code)
            elif code not in unmatched:
                unmatched.append(code)
    return [c for c in valid_countries if c in found], unmatched


def _build_field(field_cfg, doc, value, location, target_sheet, target_cell, scope, country=None):
    required = field_cfg.get("required", True)
    if value is not None:
        status, notes = "mapped", ""
    elif required:
        status, notes = "missing", f"Missing required value in {doc.source_file}."
    else:
        status, notes = "optional_missing", "Optional historical value not present."
    return MappedField(
        field_name=field_cfg["field_name"], scope=scope, country=country,
        target_sheet=target_sheet, target_cell=target_cell, extracted_value=value,
        approved_value=value, source_doc_key=field_cfg["source_doc"],
        source_file=doc.source_file, source_location=location,
        required=required, status=status, notes=notes,
    )


def map_documents(
    extracted_docs: dict[str, ExtractedDocument],
    config_path: str | Path = "config/cost_sheet_mapping.json",
) -> MappingResult:
    cfg = json.loads(Path(config_path).read_text())
    sheet, countries, aliases = cfg["template_sheet"], cfg["countries"], cfg.get("country_aliases", {})
    participating, unmatched = detect_participating_countries(extracted_docs["commercial_summary"], countries, aliases)
    fields: list[MappedField] = []

    for f_cfg in cfg["article_fields"]:
        doc = extracted_docs[f_cfg["source_doc"]]
        val, loc = find_key_value(doc, f_cfg["source_key"])
        fields.append(_build_field(f_cfg, doc, val, loc, sheet, f_cfg["target_cell"], "article"))

    for t_cfg in cfg["country_tables"].values():
        for country in participating:
            row_num = t_cfg["start_row"] + countries.index(country)
            for f_cfg in t_cfg["fields"]:
                doc = extracted_docs[f_cfg["source_doc"]]
                cell = f"{f_cfg['target_col']}{row_num}"
                if "source_key" in f_cfg:
                    val, loc = find_key_value(doc, f_cfg["source_key"])
                else:
                    val, loc = find_country_value(doc, country, f_cfg["source_columns"], aliases, f_cfg.get("source_table_hint"))
                fields.append(_build_field(f_cfg, doc, val, loc, sheet, cell, "country", country))

    return MappingResult(participating_countries=participating, unmatched_countries=unmatched, fields=fields)
