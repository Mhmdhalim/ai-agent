import pytest

from config import MAX_CHARS
from functions.get_file_content import get_file_content


@pytest.fixture
def workspace(tmp_path):
    file = tmp_path / "sample.txt"
    file.write_text("Hello World", encoding="utf-8")
    return tmp_path


def test_valid_file(workspace):
    result = get_file_content(str(workspace), "sample.txt")

    assert result == "Hello World"


def test_missing_file(workspace):
    result = get_file_content(str(workspace), "missing.txt")

    assert result == "Error: 'missing.txt' is not a file."


def test_directory_instead_of_file(workspace):
    result = get_file_content(str(workspace), ".")

    assert result == "Error: '.' is not a file."


def test_outside_working_directory(workspace):
    result = get_file_content(str(workspace), "../sample.txt")

    assert result == "Error: Cannot access outside the working directory."


def test_large_file(workspace):
    file = workspace / "large.txt"
    content = "a" * (MAX_CHARS + 100)
    file.write_text(content, encoding="utf-8")

    result = get_file_content(str(workspace), "large.txt")

    assert result[:MAX_CHARS] == "a" * MAX_CHARS
    assert result[MAX_CHARS:] == (
        f'\n[File "large.txt" truncated at {MAX_CHARS} characters]'
    )


def test_invalid_encoding(workspace):
    file = workspace / "invalid.txt"
    file.write_bytes(b"\xff\xfe\xff")

    result = get_file_content(str(workspace), "invalid.txt")

    assert result.startswith("Error reading file:")
