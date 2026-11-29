import subprocess
from unittest.mock import MagicMock

import pytest

from config import SANDBOX_IMAGE, SANDBOX_TIMEOUT
from sandbox import execute_in_sandbox

# ========================================
# Fixtures
# ========================================


@pytest.fixture
def workspace(tmp_path):

    file = tmp_path / "main.py"

    file.write_text("print('Hello World')", encoding="utf-8")

    return tmp_path


@pytest.fixture
def mock_subprocess(monkeypatch):

    mock_run = MagicMock()

    monkeypatch.setattr("sandbox.subprocess.run", mock_run)

    return mock_run


# ========================================
# Test 1: Successful Execution
# ========================================


def test_successful_execution(workspace, mock_subprocess):

    mock_subprocess.return_value = MagicMock(
        stdout="Hello World\n", stderr="", returncode=0
    )

    result = execute_in_sandbox(str(workspace), "main.py")

    assert "Hello World" in result
    assert "Exit code: 0" in result
    assert mock_subprocess.call_count == 2


# ========================================
# Test 2: Outside Working Directory
# ========================================


def test_outside_directory(workspace, mock_subprocess):

    result = execute_in_sandbox(str(workspace), "../main.py")

    assert result == ("Error: Cannot execute files outside the working directory.")

    mock_subprocess.assert_not_called()


# ========================================
# Test 3: Missing File
# ========================================


def test_missing_file(workspace, mock_subprocess):

    result = execute_in_sandbox(str(workspace), "missing.py")

    assert result == "Error: 'missing.py' is not a file."

    mock_subprocess.assert_not_called()


# ========================================
# Test 4: Invalid File Extension
# ========================================


def test_invalid_extension(workspace, mock_subprocess):

    file = workspace / "notes.txt"

    file.write_text("Hello", encoding="utf-8")

    result = execute_in_sandbox(str(workspace), "notes.txt")

    assert result == ("Error: 'notes.txt' is not a Python file.")

    mock_subprocess.assert_not_called()


# ========================================
# Test 5: Security Configuration
# ========================================


def test_security_configuration(workspace, mock_subprocess):

    mock_subprocess.return_value = MagicMock(
        stdout="Hello World", stderr="", returncode=0
    )

    execute_in_sandbox(str(workspace), "main.py")

    command = mock_subprocess.call_args_list[0].args[0]

    assert command[:2] == ["docker", "run"]

    assert "--rm" in command
    assert "--read-only" in command

    assert command[command.index("--network") + 1] == "none"

    assert command[command.index("--cap-drop") + 1] == "ALL"

    assert command[command.index("--security-opt") + 1] == "no-new-privileges"

    assert command[command.index("--pull") + 1] == "never"

    assert "--memory" in command
    assert "--memory-swap" in command
    assert "--cpus" in command
    assert "--pids-limit" in command

    mount = command[command.index("--mount") + 1]

    assert mount == (
        f"type=bind,source={workspace.resolve()},target=/workspace,readonly"
    )

    assert SANDBOX_IMAGE in command


# ========================================
# Test 6: Script Arguments
# ========================================


def test_script_arguments(workspace, mock_subprocess):

    mock_subprocess.return_value = MagicMock(stdout="Success", stderr="", returncode=0)

    execute_in_sandbox(str(workspace), "main.py", args=["10", "20"])

    command = mock_subprocess.call_args_list[0].args[0]

    assert command[-3:] == ["/workspace/main.py", "10", "20"]


# ========================================
# Test 7: Execution Timeout
# ========================================


def test_execution_timeout(workspace, mock_subprocess):

    mock_subprocess.side_effect = [
        subprocess.TimeoutExpired(cmd=["docker", "run"], timeout=SANDBOX_TIMEOUT),
        MagicMock(returncode=0),
    ]

    result = execute_in_sandbox(str(workspace), "main.py")

    assert result == (f"Error: Execution timed out after {SANDBOX_TIMEOUT} seconds.")

    assert mock_subprocess.call_count == 2


# ========================================
# Test 8: Container Cleanup
# ========================================


def test_container_cleanup(workspace, mock_subprocess):

    mock_subprocess.return_value = MagicMock(stdout="Success", stderr="", returncode=0)

    execute_in_sandbox(str(workspace), "main.py")

    run_command = mock_subprocess.call_args_list[0].args[0]

    cleanup_command = mock_subprocess.call_args_list[1].args[0]

    container_name = run_command[run_command.index("--name") + 1]

    assert cleanup_command == ["docker", "rm", "-f", container_name]


# ========================================
# Test 9: Docker Unavailable
# ========================================


def test_docker_unavailable(workspace, mock_subprocess):

    mock_subprocess.side_effect = FileNotFoundError()

    result = execute_in_sandbox(str(workspace), "main.py")

    assert result == ("Error: Docker is not installed or unavailable.")


# ========================================
# Test 10: Python Execution Error
# ========================================


def test_python_execution_error(workspace, mock_subprocess):

    mock_subprocess.return_value = MagicMock(
        stdout="", stderr="ZeroDivisionError", returncode=1
    )

    result = execute_in_sandbox(str(workspace), "main.py")

    assert "ZeroDivisionError" in result
    assert "Exit code: 1" in result
