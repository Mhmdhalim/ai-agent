import subprocess

import pytest

from config import SANDBOX_IMAGE
from sandbox import execute_in_sandbox


@pytest.fixture
def docker_available():

    try:
        result = subprocess.run(
            ["docker", "image", "inspect", SANDBOX_IMAGE],
            capture_output=True,
            timeout=10,
        )

        if result.returncode != 0:
            pytest.skip("Sandbox image is unavailable.")

    except (OSError, subprocess.TimeoutExpired):
        pytest.skip("Docker is unavailable.")


def test_real_execution(tmp_path, docker_available):

    file = tmp_path / "main.py"

    file.write_text("print('Hello from Docker')", encoding="utf-8")

    tmp_path.chmod(0o755)
    file.chmod(0o644)

    result = execute_in_sandbox(str(tmp_path), "main.py")

    assert "Hello from Docker" in result
    assert "Exit code: 0" in result


def test_real_security_isolation(tmp_path, docker_available):

    file = tmp_path / "security_check.py"

    file.write_text(
        """
import os
import socket

print("Non-root:", os.getuid() != 0)
print("API key absent:", "OPENROUTER_API_KEY" not in os.environ)

try:
    socket.create_connection(("1.1.1.1", 443), timeout=3)
    print("Network accessible")
except OSError:
    print("Network blocked")

try:
    with open("/workspace/check.txt", "w") as f:
        f.write("Hello")
    print("Writing allowed")
except OSError:
    print("Writing blocked")
""",
        encoding="utf-8",
    )

    tmp_path.chmod(0o755)
    file.chmod(0o644)

    result = execute_in_sandbox(str(tmp_path), "security_check.py")

    assert "Non-root: True" in result
    assert "API key absent: True" in result
    assert "Network blocked" in result
    assert "Writing blocked" in result
    assert "Exit code: 0" in result

    assert not (tmp_path / "check.txt").exists()
