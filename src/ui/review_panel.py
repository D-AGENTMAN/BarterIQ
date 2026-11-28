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
            "Extracted Value": "" if f.extracted_value is None else str(f.extracted_value),
            "Source": src,
            "Status": f.status,
            "Approved Value": "" if f.approved_value is None else str(f.approved_value),
            "Approve": f.status == "mapped",
        })

    edited = st.data_editor(
        rows, use_container_width=True, hide_index=True,
        disabled=["Country", "Destination Field", "Cell", "Extracted Value", "Source", "Status"],
        key="human_review_editor",
    )

    updated: list[MappedField] = []
    for field, row in zip(mapping.fields, edited):
        raw = str(row["Approved Value"]).strip()
        new_val = raw if raw != "" else None
        orig = "" if field.extracted_value is None else str(field.extracted_value).strip()
        updated.append(field.model_copy(update={
            "approved_value": new_val,
            "approved": bool(row["Approve"]) and new_val is not None,
            "manually_corrected": raw != orig,
        }))
    return updated


def render_export_tab(fields: list[MappedField], template_file: object) -> None:
    approved = [f for f in fields if f.approved]
    corrected = [f for f in fields if f.manually_corrected]
    c1, c2, c3 = st.columns(3)
    c1.metric("Approved Cells to Write", len(approved))
    c2.metric("Manual Corrections", len(corrected))
    c3.metric("Skipped / Unapproved", len(fields) - len(approved))

    if st.button("Generate Completed Cost Sheet & Audit Trail", type="primary"):
        with tempfile.TemporaryDirectory() as tmp_dir:
            tmp_path = Path(tmp_dir)
            tpl = tmp_path / template_file.name
            tpl.write_bytes(template_file.getvalue())
            out_name = f"Completed_{template_file.name}"
            out_path = tmp_path / out_name
            populate_cost_sheet(tpl, out_path, fields)
            st.session_state["completed_excel_bytes"] = out_path.read_bytes()
            st.session_state["completed_excel_name"] = out_name
            st.session_state["audit_csv_bytes"] = _build_audit_csv(fields)
        st.success(f"Ready: **{out_name}** + full **Audit Trail CSV** (formulas and untouched rows preserved).")

    if "completed_excel_bytes" in st.session_state:
        col_a, col_b = st.columns(2)
        col_a.download_button(
            f"Download {st.session_state['completed_excel_name']}",
            data=st.session_state["completed_excel_bytes"],
            file_name=st.session_state["completed_excel_name"],
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            type="primary", use_container_width=True,
        )
        col_b.download_button(
            "Download Audit Trail (CSV)",
            data=st.session_state["audit_csv_bytes"],
            file_name="BarterIQ_Audit_Trail.csv",
            mime="text/csv", use_container_width=True,
        )

    st.subheader("Preview of Approved Output Cells")
    st.dataframe(
        [{"Country": f.country or "Article", "Field": f.field_name, "Cell": f.target_cell,
          "Final Value": str(f.approved_value), "Corrected": "Yes" if f.manually_corrected else "No",
          "Source": f.source_file or ""} for f in approved],
        use_container_width=True, hide_index=True,
    )
