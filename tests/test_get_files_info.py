import pytest

from functions.get_files_info import get_files_info


@pytest.fixture
def workspace(tmp_path):
    file = tmp_path / "main.py"
    file.write_text("Hello", encoding="utf-8")
    return tmp_path


def test_valid_directory(workspace):
    result = get_files_info(str(workspace), ".")

    assert "main.py" in result
    assert "file_size=5 bytes" in result
    assert "is_dir=False" in result


def test_outside_directory(workspace):
    result = get_files_info(str(workspace), "..")

    assert result == "Error: Cannot access outside the working directory."


def test_missing_directory(workspace):
    result = get_files_info(str(workspace), "missing")

    assert result == "Error: 'missing' is not a directory."


def test_file_instead_of_directory(workspace):
    result = get_files_info(str(workspace), "main.py")

    assert result == "Error: 'main.py' is not a directory."
