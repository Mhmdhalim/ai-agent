import pytest

from functions.run_python_file import run_python_file


@pytest.fixture
def workspace(tmp_path):
    file = tmp_path / "main.py"
    file.write_text("print('Hello World')", encoding="utf-8")

    return tmp_path


def test_valid_python_file(workspace):
    result = run_python_file(str(workspace), "main.py")

    assert "Hello World" in result
    assert "Exit code: 0" in result


def test_python_file_with_args(workspace):
    file = workspace / "args.py"
    file.write_text("import sys\nprint(sys.argv[1])", encoding="utf-8")

    result = run_python_file(str(workspace), "args.py", ["Hello"])

    assert "Hello" in result
    assert "Exit code: 0" in result


def test_missing_file(workspace):
    result = run_python_file(str(workspace), "missing.py")

    assert result == "Error: 'missing.py' is not a file."


def test_non_python_file(workspace):
    file = workspace / "sample.txt"
    file.write_text("Hello", encoding="utf-8")

    result = run_python_file(str(workspace), "sample.txt")

    assert result == "Error: 'sample.txt' is not a Python file."


def test_outside_directory(workspace):
    result = run_python_file(str(workspace), "../main.py")

    assert result == ("Error: Cannot execute files outside the working directory.")


def test_execution_error(workspace):
    file = workspace / "error.py"
    file.write_text("raise ValueError('Something went wrong')", encoding="utf-8")

    result = run_python_file(str(workspace), "error.py")

    assert "ValueError" in result
    assert "Something went wrong" in result
    assert "Exit code: 1" in result
