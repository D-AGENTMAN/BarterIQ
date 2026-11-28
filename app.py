import streamlit as st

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

        # Streamlit's file_uploader expects extensions without a leading dot (e.g. "xlsx")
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
            {
                "Document": slot.label,
                "Status": status,
                "Details": detail,
            }
        )

st.header("Upload Summary")
st.table(validation_results)

all_ready = len(uploaded_docs) == len(DOCUMENT_SLOTS)

if all_ready:
    st.success("All 5 documents are uploaded and valid. Ready for extraction (Milestone 3).")
else:
    remaining = len(DOCUMENT_SLOTS) - len(uploaded_docs)
    st.warning(f"{remaining} document(s) still missing or invalid.")

st.button(
    "Proceed to Extraction (Coming in Milestone 3)",
    disabled=not all_ready,
    type="primary",
)
