import pytest

from functions.write_file import write_file


@pytest.fixture
def workspace(tmp_path):
    file = tmp_path / "sample.txt"
    file.write_text("Old content", encoding="utf-8")
    return tmp_path


def test_create_file(workspace):
    result = write_file(str(workspace), "new.txt", "Hello World")

    file = workspace / "new.txt"

    assert file.is_file()
    assert file.read_text(encoding="utf-8") == "Hello World"
    assert "11 characters written" in result


def test_overwrite_file(workspace):
    result = write_file(str(workspace), "sample.txt", "hello world")

    file = workspace / "sample.txt"

    assert file.read_text(encoding="utf-8") == "hello world"
    assert "11 characters written" in result


def test_nested_directory(workspace):
    result = write_file(str(workspace), "utils/helpers.py", "print('Hello')")

    new_file = workspace / "utils/helpers.py"

    assert new_file.parent.is_dir()
    assert new_file.is_file()
    assert new_file.read_text(encoding="utf-8") == "print('Hello')"
    assert "14 characters written" in result


def test_outside_directory(workspace):
    result = write_file(str(workspace), "../outside.txt", "hello")

    assert result == "Error: Cannot access outside the working directory."

    file = workspace.parent / "outside.txt"

    assert not file.exists()


def test_directory_instead_of_file(workspace):
    result = write_file(str(workspace), ".", "hello")

    assert result == "Error: '.' is a directory."
