from src.validation.file_validator import DOCUMENT_SLOTS, validate_file


def test_five_document_slots_defined():
    assert len(DOCUMENT_SLOTS) == 5


def test_valid_excel_file_passes():
    is_valid, message = validate_file("LY_Grey_Sheet.XLSX", 2048, (".xlsx", ".xls"))
    assert is_valid is True
    assert "valid" in message.lower()


def test_unsupported_extension_fails():
    is_valid, message = validate_file("notes.txt", 512, (".xlsx",))
    assert is_valid is False
    assert ".txt" in message


def test_empty_file_fails():
    is_valid, message = validate_file("empty.xlsx", 0, (".xlsx",))
    assert is_valid is False
    assert "empty" in message.lower()
