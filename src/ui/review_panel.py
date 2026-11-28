import csv
import io
from pathlib import Path
import tempfile

import streamlit as st

from src.export.excel_writer import populate_cost_sheet
from src.mapping.models import MappedField, MappingResult
from src.validation.rules import ValidationReport


def _build_audit_csv(fields: list[MappedField]) -> bytes:
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow([
        "Country", "Destination Field", "Target Cell", "Extracted Value",
        "Approved Value", "Source Document", "Source Location",
        "Validation Status", "Manually Corrected", "Approved", "Notes",
    ])
    for f in fields:
        writer.writerow([
            f.country or "Article", f.field_name, f.target_cell,
            "" if f.extracted_value is None else f.extracted_value,
            "" if f.approved_value is None else f.approved_value,
            f.source_file or "", f.source_location or "",
            f.status, "Yes" if f.manually_corrected else "No",
            "Yes" if f.approved else "No", f.notes,
        ])
    return buf.getvalue().encode("utf-8")


def render_kpi_bar(mapping: MappingResult, report: ValidationReport) -> None:
    mapped_ok = sum(1 for f in mapping.fields if f.status == "mapped")
    est_mins = max(1, round(mapped_ok * 0.25))
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Participating Countries", f"{len(mapping.participating_countries)} / 10")
    c2.metric("Fields Auto-Mapped", f"{mapped_ok} / {len(mapping.fields)}")
    c3.metric("Issues Flagged", report.error_count + report.warning_count)
    c4.metric("Est. Time Saved", f"~{est_mins} min / article")


def render_review_tab(mapping: MappingResult, report: ValidationReport) -> list[MappedField]:
    render_kpi_bar(mapping, report)
    st.caption(f"Active countries: **{', '.join(mapping.participating_countries)}** (US and AU untouched)")

    with st.expander(
        f"Validation Alerts ({report.error_count} error(s), {report.warning_count} warning(s))",
        expanded=report.error_count > 0,
    ):
        for issue in report.issues:
            prefix = f"[{issue.country or 'Article'} | {issue.target_cell or '-'}] "
            if issue.severity == "error":
                st.error(f"{prefix}{issue.message}")
            elif issue.severity == "warning":
                st.warning(f"{prefix}{issue.message}")
            else:
                st.info(f"{prefix}{issue.message}")

    rows = []
    for f in mapping.fields:
        src = f"{f.source_file} ({f.source_location})" if f.source_location else (f.source_file or "")
        rows.append({
            "Country": f.country or "Article",
            "Destination Field": f.field_name,
            "Cell": f.target_cell,
            "Extracted Value
cat << 'EOF' > tests/test_excel_extractor.py
from pathlib import Path
from src.extractors.excel_extractor import extract_excel

SAMPLE_DIR = Path("sample_data")


def test_extract_cargo_schedule_excel():
    doc = extract_excel(SAMPLE_DIR / "Cargo_Schedule.xlsx")
    assert doc.file_type == "excel"
    assert len(doc.tables) == 1
    by_country = {r.values["Country"]: r.values for r in doc.tables[0].rows}
    assert len(by_country) == 8
    assert by_country["DE"]["Cargo Ready Date"] == "2026-08-05"
    assert by_country["IE"]["Cargo Ready Date"] is None


def test_extract_py_cost_sheet_multi_table():
    doc = extract_excel(SAMPLE_DIR / "PY_Cost_Sheet.xlsx")
    assert doc.file_type == "excel"
    assert len(doc.tables) == 2
    t2_by_country = {r.values["Country"]: r.values for r in doc.tables[1].rows}
    assert t2_by_country["DE"]["Quantity"] == 12000
    assert t2_by_country["AU"]["Quantity"] is None
