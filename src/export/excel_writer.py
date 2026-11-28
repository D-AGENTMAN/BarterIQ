from pathlib import Path
from typing import Any

from openpyxl import load_workbook

from src.mapping.models import MappedField
from src.validation.rules import NUMERIC_FIELDS, parse_number


def _coerce_excel_value(field_name: str, value: Any) -> Any:
    """Convert numeric strings to int/float so Excel formulas calculate properly."""
    if value is None:
        return None
    if field_name in NUMERIC_FIELDS:
        num = parse_number(value)
        if num is not None:
            return int(num) if num.is_integer() else num
    return value


def populate_cost_sheet(
    template_path: str | Path,
    output_path: str | Path,
    fields: list[MappedField],
) -> Path:
    """Populate approved values into a copy of the Current Year Cost Sheet template.

    Preserves original formatting, formulas, column widths, and VBA macros (.xlsm).
    """
    src_path = Path(template_path)
    dst_path = Path(output_path)
    if src_path.resolve() == dst_path.resolve():
        raise ValueError("Output path must be different from the original template path.")

    is_macro_file = src_path.suffix.lower() == ".xlsm"
    workbook = load_workbook(filename=src_path, data_only=False, keep_vba=is_macro_file)
    try:
        for field in fields:
            if not field.approved or field.approved_value is None:
                continue
            if field.target_sheet not in workbook.sheetnames:
                raise ValueError(f"Target sheet '{field.target_sheet}' not found in template.")

            sheet = workbook[field.target_sheet]
            existing = sheet[field.target_cell].value
            if isinstance(existing, str) and existing.startswith("="):
                raise ValueError(
                    f"Refusing to overwrite formula in {field.target_sheet}!{field.target_cell}: {existing}"
                )

            sheet[field.target_cell].value = _coerce_excel_value(
                field.field_name, field.approved_value
            )

        dst_path.parent.mkdir(parents=True, exist_ok=True)
        workbook.save(dst_path)
    finally:
        workbook.close()

    return dst_path
