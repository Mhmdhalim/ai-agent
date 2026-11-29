import pytest

from call_function import call_function


@pytest.fixture
def workspace(tmp_path, monkeypatch):
    file = tmp_path / "main.py"
    file.write_text("print('Hello')", encoding="utf-8")

    monkeypatch.setattr("call_function.WORKING_DIRECTORY", tmp_path)

    return tmp_path


def test_get_files_info(workspace):
    result = call_function("get_files_info", "{}")

    assert "main.py" in result


def test_get_file_content(workspace):
    result = call_function("get_file_content", '{"file_path": "main.py"}')

    assert result == "print('Hello')"


def test_unknown_function():
    result = call_function("unknown_function", "{}")

    assert result == "Error: Unknown function 'unknown_function'."


def test_invalid_json():
    result = call_function("get_file_content", "hello")

    assert result == "Error: Invalid JSON arguments."


def test_invalid_arguments_type():
    result = call_function("get_file_content", '["main.py"]')

    assert result == "Error: Arguments must be a dictionary."


def test_missing_arguments(workspace):
    result = call_function("get_file_content", "{}")

    assert result == "Error: Invalid arguments."


def test_override_working_directory(workspace):
    result = call_function("get_files_info", '{"working_directory": "../"}')

    assert result == "Error: Cannot override working directory."


@pytest.mark.parametrize(
    "function_name, arguments, expected",
    [
        (
            "write_file",
            '{"file_path": "main.py", "content": "Hello"}',
            "Error: File writing is disabled.",
        ),
        (
            "run_python_file",
            '{"file_path": "main.py"}',
            "Error: Python execution is disabled until sandboxing is implemented.",
        ),
    ],
)
def test_disabled_function(workspace, monkeypatch, function_name, arguments, expected):
    monkeypatch.setattr("call_function.ALLOW_FILE_WRITING", False)

    result = call_function(function_name, arguments)

    assert result == expected

    file = workspace / "main.py"

    assert file.read_text(encoding="utf-8") == "print('Hello')"


def test_write_file_approved(workspace, monkeypatch):

    monkeypatch.setattr("call_function.ALLOW_FILE_WRITING", True)

    monkeypatch.setattr("builtins.input", lambda _: "y")

    result = call_function(
        "write_file", '{"file_path": "hello.txt", "content": "Hello World"}'
    )

    file = workspace / "hello.txt"

    assert file.is_file()
    assert file.read_text(encoding="utf-8") == "Hello World"
    assert "Successfully wrote" in result


def test_write_file_rejected(workspace, monkeypatch):

    monkeypatch.setattr("call_function.ALLOW_FILE_WRITING", True)

    monkeypatch.setattr("builtins.input", lambda _: "n")

    result = call_function(
        "write_file", '{"file_path": "hello.txt", "content": "Hello World"}'
    )

    file = workspace / "hello.txt"

    assert result == "Error: Operation rejected by the user."
    assert not file.exists()
