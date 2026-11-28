from pathlib import Path
import tempfile

import streamlit as st

from src.extractors.dispatcher import extract_document
from src.validation.file_validator import DOCUMENT_SLOTS, validate_file

st.set_page_config(
    page_title="BarterIQ — Procurement Document Automation",
    page_icon="📊",
    layout="wide",
)

st.title("BarterIQ")
st.caption("Local-first procurement document automation (MVP)")

st.header("Step 1: Upload Procurement Documents")
st.write(
    "Upload the four source documents and the destination CY Grey Sheet template. "
    "To replace any file, click the × next to it or browse for a new file."
)

uploaded_docs: dict[str, object] = {}
validation_results: list[dict[str, str]] = []

for slot in DOCUMENT_SLOTS:
    with st.container(border=True):
        st.subheader(slot.label)
        st.caption(slot.purpose)

        allowed_types = [ext.lstrip(".") for ext in slot.allowed_extensions]
        uploaded_file = st.file_uploader(
            label=f"Upload {slot.label}",
            type=allowed_types,
            key=slot.key,
            label_visibility="collapsed",
        )

        if uploaded_file is None:
            status = "Missing"
            detail = f"Expected: {', '.join(slot.allowed_extensions)}"
            st.info(f"No file uploaded yet. ({detail})")
        else:
            is_valid, message = validate_file(
                filename=uploaded_file.name,
                size_bytes=uploaded_file.size,
                allowed_extensions=slot.allowed_extensions,
            )
            if is_valid:
                status = "Ready"
                detail = f"{uploaded_file.name} ({uploaded_file.size:,} bytes)"
                uploaded_docs[slot.key] = uploaded_file
                st.success(f"Uploaded: **{uploaded_file.name}** — {message}")
            else:
                status = "Invalid"
                detail = f"{uploaded_file.name} — {message}"
                st.error(f"Validation error for **{uploaded_file.name}**: {message}")

        validation_results.append(
            {"Document": slot.label, "Status": status, "Details": detail}
        )

st.header("Upload Summary")
st.table(validation_results)

all_ready = len(uploaded_docs) == len(DOCUMENT_SLOTS)

if all_ready:
    st.success("All 5 documents are uploaded and valid.")
else:
    remaining = len(DOCUMENT_SLOTS) - len(uploaded_docs)
    st.warning(f"{remaining} document(s) still missing or invalid.")

# Step 2: Run Extraction on the 4 source documents
SOURCE_KEYS = ("ly_grey_sheet", "one_pager", "aclp", "design_brief")

if st.button("Extract Source Documents", disabled=not all_ready, type="primary"):
    extracted_results = {}
    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp_path = Path(tmp_dir)
        for key in SOURCE_KEYS:
            file_obj = uploaded_docs[key]
            temp_file = tmp_path / file_obj.name
            temp_file.write_bytes(file_obj.getvalue())
            extracted_results[key] = extract_document(temp_file)

    st.session_state["extracted_docs"] = extracted_results

if "extracted_docs" in st.session_state:
    st.header("Step 2: Extracted Source Data Preview")
    for slot in DOCUMENT_SLOTS:
        if slot.key not in st.session_state["extracted_docs"]:
            continue

        doc = st.session_state["extracted_docs"][slot.key]
        with st.expander(
            f"{slot.label} — {doc.source_file} "
            f"({len(doc.tables)} table(s), {len(doc.text_blocks)} text block(s))",
            expanded=False,
        ):
            for warning in doc.warnings:
                st.warning(warning)

            for table in doc.tables:
                st.markdown(f"**Table — {table.location}**")
                st.dataframe(
                    [{"Row #": row.row_index, **row.values} for row in table.rows],
                    use_container_width=True,
                )

            if doc.text_blocks:
                st.markdown("**Extracted Text Blocks**")
                for block in doc.text_blocks:
                    st.text(f"[{block.location}] {block.text}")
