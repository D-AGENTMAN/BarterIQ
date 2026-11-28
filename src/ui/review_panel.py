from pathlib import Path
import tempfile

import streamlit as st

from src.export.excel_writer import populate_cost_sheet
from src.mapping.models import MappedField, MappingResult
from src.validation.rules import ValidationReport


def render_validation_summary(report: ValidationReport) -> None:
    st.subheader("Validation Summary")
    col1, col2, col3 = st.columns(3)
    col1.metric("Errors (Action Required)", report.error_count)
    col2.metric("Warnings", report.warning_count)
    info_count = sum(1 for i in report.issues if i.severity == "info")
    col3.metric("Info Notices", info_count)

    for issue in report.issues:
        prefix = f"[{issue.country or 'Article'} | {issue.target_cell or '-'}] "
        if issue.severity == "error":
            st.error(f"{prefix}{issue.message}")
        elif issue.severity == "warning":
            st.warning(f"{prefix}{issue.message}")
        else:
            st.info(f"{prefix}{issue.message}")


def render_review_and_export(
    mapping: MappingResult,
    report: ValidationReport,
    template_file: object,
) -> None:
    st.header("Step 3: Human Review & Approval")
    st.write(
        "Review every extracted value below. Edit **Approved Value** to fix missing or "
        "incorrect values, check **Approve**, then generate your completed Current Year Cost Sheet."
    )
    render_validation_summary(report)

    rows = []
    for f in mapping.fields:
        source_info = f.source_file or ""
        if f.source_location:
            source_info = f"{source_info} ({f.source_location})"
        rows.append(
            {
                "Country": f.country or "Article",
                "Destination Field": f.field_name,
                "Cell": f.target_cell,
                "Extracted Value": "" if f.extracted_value is None else str(f.extracted_value),
                "Source": source_info,
                "Status": f.status,
                "Approved Value": "" if f.approved_value is None else str(f.approved_value),
                "Approve": f.status == "mapped",
            }
        )

    edited_rows = st.data_editor(
        rows,
        use_container_width=True,
        hide_index=True,
        disabled=["Country", "Destination Field", "Cell", "Extracted Value", "Source", "Status"],
        key="human_review_editor",
    )

    st.header("Step 4: Generate & Download Completed Current Year Cost Sheet")
    if st.button("Generate Completed Current Year Cost Sheet", type="primary"):
        updated_fields: list[MappedField] = []
        for field, edited in zip(mapping.fields, edited_rows):
            raw_val = str(edited["Approved Value"]).strip()
            new_val = raw_val if raw_val != "" else None
            orig_str = "" if field.extracted_value is None else str(field.extracted_value).strip()
            updated_fields.append(
                field.model_copy(
                    update={
                        "approved_value": new_val,
                        "approved": bool(edited["Approve"]) and new_val is not None,
                        "manually_corrected": raw_val != orig_str,
                    }
                )
            )

        with tempfile.TemporaryDirectory() as tmp_dir:
            tmp_path = Path(tmp_dir)
            tpl_path = tmp_path / template_file.name
            tpl_path.write_bytes(template_file.getvalue())
            out_name = f"Completed_{template_file.name}"
            out_path = tmp_path / out_name
            populate_cost_sheet(tpl_path, out_path, updated_fields)
            st.session_state["completed_excel_bytes"] = out_path.read_bytes()
            st.session_state["completed_excel_name"] = out_name

        approved_count = sum(1 for f in updated_fields if f.approved)
        corrected_count = sum(1 for f in updated_fields if f.manually_corrected)
        st.success(
            f"Generated **{out_name}** with {approved_count} approved field(s) "
            f"({corrected_count} manually corrected). Formulas and non-participating rows preserved."
        )

    if "completed_excel_bytes" in st.session_state:
        st.download_button(
            label=f"Download {st.session_state['completed_excel_name']}",
            data=st.session_state["completed_excel_bytes"],
            file_name=st.session_state["completed_excel_name"],
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            type="primary",
        )
