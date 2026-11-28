from dataclasses import dataclass
from pathlib import Path
import tempfile

from sample_data import generate_samples


@dataclass
class DemoFile:
    """In-memory file matching Streamlit's UploadedFile interface."""

    name: str
    _data: bytes

    @property
    def size(self) -> int:
        return len(self._data)

    def getvalue(self) -> bytes:
        return self._data


DEMO_FILENAMES = {
    "py_cost_sheet": "PY_Cost_Sheet.xlsx",
    "commercial_summary": "Commercial_Summary.pdf",
    "cargo_schedule": "Cargo_Schedule.xlsx",
    "product_spec": "Product_Specification.docx",
    "cy_cost_sheet": "CY_Cost_Sheet_Template.xlsx",
}


def load_demo_files() -> dict[str, DemoFile]:
    """Generate fresh synthetic documents in a temp folder and return them in memory."""
    original_dir = generate_samples.OUTPUT_DIR
    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp_path = Path(tmp_dir)
        generate_samples.OUTPUT_DIR = tmp_path
        try:
            generate_samples.create_py_cost_sheet()
            generate_samples.create_commercial_summary_pdf()
            generate_samples.create_cargo_schedule_excel()
            generate_samples.create_product_spec_docx()
            generate_samples.create_cy_cost_sheet_template()
        finally:
            generate_samples.OUTPUT_DIR = original_dir

        return {
            key: DemoFile(name=fname, _data=(tmp_path / fname).read_bytes())
            for key, fname in DEMO_FILENAMES.items()
        }
