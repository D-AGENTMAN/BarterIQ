from datetime import date, datetime
import re
from typing import Any, Literal

from pydantic import BaseModel, Field

from src.mapping.models import MappedField, MappingResult

NUMERIC_FIELDS = {
    "Prev. Unit Cost", "CY Indicative Price",
    "Prev. Retail Price", "New Retail Price",
    "Prev. Year Quantity", "New Quantity",
}
DATE_FIELDS = {"OSD", "CRD"}
DATE_FORMATS = ("%Y-%m-%d", "%d-%b-%y", "%d/%m/%Y", "%m/%d/%Y")


class ValidationIssue(BaseModel):
    severity: Literal["error", "warning", "info"]
    code: str
    message: str
    field_name: str | None = None
    country: str | None = None
    target_cell: str | None = None
    source_file: str | None = None


class ValidationReport(BaseModel):
    issues: list[ValidationIssue] = Field(default_factory=list)

    @property
    def error_count(self) -> int:
        return sum(1 for i in self.issues if i.severity == "error")

    @property
    def warning_count(self) -> int:
        return sum(1 for i in self.issues if i.severity == "warning")


def parse_number(value: Any) -> float | None:
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return float(value)
    if isinstance(value, str):
        cleaned = re.sub(r"^[A-Za-z$€£]+\s*", "", value.strip()).replace(",", "")
        try:
            return float(cleaned)
        except ValueError:
            return None
    return None


def parse_date(value: Any) -> date | None:
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if isinstance(value, str):
        text = value.strip()
        for fmt in DATE_FORMATS:
            try:
                return datetime.strptime(text, fmt).date()
            except ValueError:
                continue
    return None


def validate_mapping(result: MappingResult) -> ValidationReport:
    """Run deterministic procurement validation rules on mapped fields."""
    issues: list[ValidationIssue] = []
    seen_cells: set[str] = set()
    by_country: dict[str, dict[str, MappedField]] = {}

    for country in result.unmatched_countries:
        issues.append(ValidationIssue(
            severity="warning", code="UNMATCHED_COUNTRY", country=country,
            message=f"Country '{country}' was found in source data but is not in the CY template.",
        ))

    for f in result.fields:
        if f.target_cell in seen_cells:
            issues.append(ValidationIssue(
                severity="error", code="DUPLICATE_TARGET", field_name=f.field_name,
                country=f.country, target_cell=f.target_cell, source_file=f.source_file,
                message=f"Duplicate mapping targeting cell {f.target_cell}.",
            ))
        seen_cells.add(f.target_cell)

        if f.country:
            by_country.setdefault(f.country, {})[f.field_name] = f

        if f.status == "missing":
            issues.append(ValidationIssue(
                severity="error", code="MISSING_REQUIRED", field_name=f.field_name,
                country=f.country, target_cell=f.target_cell, source_file=f.source_file,
                message=f.notes or f"Missing required value for {f.field_name}.",
            ))
            continue
        if f.status == "optional_missing":
            issues.append(ValidationIssue(
                severity="info", code="OPTIONAL_MISSING", field_name=f.field_name,
                country=f.country, target_cell=f.target_cell, source_file=f.source_file,
                message=f.notes or f"Optional field {f.field_name} not present.",
            ))
            continue
        if f.status == "conflict":
            issues.append(ValidationIssue(
                severity="error", code="CONFLICT", field_name=f.field_name,
                country=f.country, target_cell=f.target_cell, source_file=f.source_file,
                message=f.notes or f"Conflicting values detected for {f.field_name}.",
            ))
            continue

        if f.field_name in NUMERIC_FIELDS:
            num = parse_number(f.extracted_value)
            if num is None or num <= 0:
                issues.append(ValidationIssue(
                    severity="error", code="INVALID_NUMBER", field_name=f.field_name,
                    country=f.country, target_cell=f.target_cell, source_file=f.source_file,
                    message=f"Expected a positive number for {f.field_name}, got '{f.extracted_value}'.",
                ))
        elif f.field_name in DATE_FIELDS and parse_date(f.extracted_value) is None:
            issues.append(ValidationIssue(
                severity="error", code="INVALID_DATE", field_name=f.field_name,
                country=f.country, target_cell=f.target_cell, source_file=f.source_file,
                message=f"Unrecognized date format for {f.field_name}: '{f.extracted_value}'.",
            ))

    for country, fields_map in by_country.items():
        osd = parse_date(fields_map["OSD"].extracted_value) if "OSD" in fields_map else None
        crd = parse_date(fields_map["CRD"].extracted_value) if "CRD" in fields_map else None
        if osd and crd and crd >= osd:
            issues.append(ValidationIssue(
                severity="error", code="CRD_AFTER_OSD", field_name="CRD", country=country,
                target_cell=fields_map["CRD"].target_cell,
                message=f"For {country}, CRD ({crd}) must be earlier than OSD ({osd}).",
            ))
        cost = parse_number(fields_map["CY Indicative Price"].extracted_value) if "CY Indicative Price" in fields_map else None
        retail = parse_number(fields_map["New Retail Price"].extracted_value) if "New Retail Price" in fields_map else None
        if cost is not None and retail is not None and cost >= retail:
            issues.append(ValidationIssue(
                severity="warning", code="COST_EXCEEDS_RETAIL", field_name="CY Indicative Price",
                country=country, target_cell=fields_map["CY Indicative Price"].target_cell,
                message=f"For {country}, Indicative Price ({cost}) >= New Retail Price ({retail}).",
            ))

    return ValidationReport(issues=issues)
