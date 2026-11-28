from pathlib import Path
import tempfile

import streamlit as st

from src.extractors.dispatcher import extract_document
from src.mapping.mapper import map_documents
from src.ui.demo_loader import load_demo_files
from src.ui.review_panel import render_export_tab, render_review_tab
from src.ui.styles import inject_custom_css, render_hero_banner
from src.validation.cross_checks import apply_cross_document_checks
from src.validation.file_validator import DOCUMENT_SLOTS, validate_file
from src.validation.rules import validate_mapping

st.set_page_config(page_title="BarterIQ — Procurement Automation", page_icon="📊", layout="wide")
inject_custom_css()

with st.sidebar:
    st.title("BarterIQ")
    st.caption("Local-first procurement document automation")
    use_demo = st.toggle(
        "Load Built-In 8-Country Demo",
        value=True,
        help="Auto-loads 5 fictional documents (DE, AT, CH, SI, HU, IT, GB, IE) with built-in edge cases.",
    )
    st.info(
        "Demo uses 100% synthetic data: 8 participating countries, 1 missing CRD (IE), "
        "and 1 cross-document OSD conflict (AT)."
    )

if "completed_excel_bytes" in st.session_state:
    stage_label = "Export Ready"
elif "mapping_result" in st.session_state:
    stage_label = "Human Review Active"
else:
    stage_label = "Step 1: Document Intake"

render_hero_banner(stage_label)

demo_files = load_demo_files() if use_demo else {}
tab1, tab2, tab3 = st.tabs([
    "1. Upload Documents",
    "2. Validation & Human Review",
    "3. Export & Audit Trail",
])

uploaded_docs: dict[str, object] = {}
with tab1:
    cols = st.columns(2)
    for idx, slot in enumerate(DOCUMENT_SLOTS):
        with cols[idx % 2], st.container(border=True):
            st.subheader(slot.label)
            st.caption(slot.purpose)
            if use_demo:
                f_obj = demo_files[slot.key]
                st.success(f"Demo loaded: **{f_obj.name}** ({f_obj.size:,} bytes)")
            else:
                f_obj = st.file_uploader(
                    f"Upload {slot.label}",
                    type=[e.lstrip(".") for e in slot.allowed_extensions],
                    key=slot.key, label_visibility="collapsed",
                )
            if f_obj is not None:
                ok, msg = validate_file(f_obj.name, f_obj.size, slot.allowed_extensions)
                if ok:
                    uploaded_docs[slot.key] = f_obj
                else:
                    st.error(msg)

    all_ready = len(uploaded_docs) == len(DOCUMENT_SLOTS)
    source_keys = ("py_cost_sheet", "commercial_summary", "cargo_schedule", "product_spec")
    if st.button("Extract, Map & Cross-Validate All Documents", disabled=not all_ready, type="primary"):
        extracted = {}
        with tempfile.TemporaryDirectory() as tmp_dir:
            tmp_path = Path(tmp_dir)
            for key in source_keys:
                f_obj = uploaded_docs[key]
                p = tmp_path / f_obj.name
                p.write_bytes(f_obj.getvalue())
                extracted[key] = extract_document(p)
        mapping = map_documents(extracted)
        apply_cross_document_checks(mapping, extracted)
        st.session_state["mapping_result"] = mapping
        st.session_state["validation_report"] = validate_mapping(mapping)
        st.session_state.pop("completed_excel_bytes", None)
        st.success("Extraction & validation complete! Open **Tab 2: Validation & Human Review**.")

with tab2:
    if "mapping_result" not in st.session_state:
        st.info("Upload documents and click **Extract, Map & Cross-Validate** in Tab 1 first.")
    else:
        st.session_state["reviewed_fields"] = render_review_tab(
            st.session_state["mapping_result"], st.session_state["validation_report"]
        )

with tab3:
    if "reviewed_fields" not in st.session_state or not all_ready:
        st.info("Complete extraction and review in Tabs 1 and 2 first.")
    else:
        render_export_tab(st.session_state["reviewed_fields"], uploaded_docs["cy_cost_sheet"])
