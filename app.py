from pathlib import Path
import tempfile

import streamlit as st

from src.extractors.dispatcher import extract_document
from src.mapping.mapper import map_documents
from src.ui.demo_loader import load_demo_files
from src.ui.review_panel import render_review_and_export
from src.validation.file_validator import DOCUMENT_SLOTS, validate_file
from src.validation.rules import validate_mapping

st.set_page_config(
    page_title="BarterIQ — Procurement Document Automation",
    page_icon="📊",
    layout="wide",
)

with st.sidebar:
    st.header("Quick Demo Mode")
    use_demo = st.toggle(
        "Load Built-In Synthetic Demo Files",
        value=False,
        help="Auto-loads 5 fictional sample documents so you can test BarterIQ immediately.",
    )
    st.caption(
        "Demo mode uses 100% synthetic data. Never upload confidential company files "
        "to a public cloud demo."
    )

st.title("BarterIQ")
st.caption("Local-first procurement document automation (MVP)")

demo_files = load_demo_files() if use_demo else {}

st.header("Step 1: Upload Procurement Documents")
uploaded_docs: dict[str, object] = {}
validation_results: list[dict[str, str]] = []

for slot in DOCUMENT_SLOTS:
    with st.container(border=True):
        st.subheader(slot.label)
        st.caption(slot.purpose)
        if use_demo:
            uploaded_file = demo_files[slot.key]
            st.info(f"Demo file loaded: **{uploaded_file.name}**")
        else:
            allowed_types = [ext.lstrip(".") for ext in slot.allowed_extensions]
            uploaded_file = st.file_uploader(
                label=f"Upload {slot.label}",
                type=allowed_types,
                key=slot.key,
                label_visibility="collapsed",
            )

        if uploaded_file is None:
            status, detail = "Missing", f"Expected: {', '.join(slot.allowed_extensions)}"
        else:
            is_valid, message = validate_file(
                uploaded_file.name, uploaded_file.size, slot.allowed_extensions
            )
            if is_valid:
                status = "Ready"
                detail = f"{uploaded_file.name} ({uploaded_file.size:,} bytes)"
                uploaded_docs[slot.key] = uploaded_file
                if not use_demo:
                    st.success(f"Uploaded: **{uploaded_file.name}**")
            else:
                status, detail = "Invalid", f"{uploaded_file.name} — {message}"
                st.error(detail)

        validation_results.append({"Document": slot.label, "Status": status, "Details": detail})

st.table(validation_results)
all_ready = len(uploaded_docs) == len(DOCUMENT_SLOTS)

SOURCE_KEYS = ("py_cost_sheet", "commercial_summary", "cargo_schedule", "product_spec")
if st.button("Extract, Map & Validate Documents", disabled=not all_ready, type="primary"):
    extracted_results = {}
    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp_path = Path(tmp_dir)
        for key in SOURCE_KEYS:
            file_obj = uploaded_docs[key]
            temp_file = tmp_path / file_obj.name
            temp_file.write_bytes(file_obj.getvalue())
            extracted_results[key] = extract_document(temp_file)

    st.session_state["mapping_result"] = map_documents(extracted_results)
    st.session_state["validation_report"] = validate_mapping(st.session_state["mapping_result"])
    st.session_state.pop("completed_excel_bytes", None)

if "mapping_result" in st.session_state and all_ready:
    mapping = st.session_state["mapping_result"]
    report = st.session_state["validation_report"]
    st.header("Step 2: Extraction & Mapping Overview")
    st.info(
        f"Participating countries detected: **{', '.join(mapping.participating_countries) or 'None'}** "
        f"({len(mapping.fields)} destination cells mapped)."
    )
    render_review_and_export(mapping, report, uploaded_docs["cy_cost_sheet"])
