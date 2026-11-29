import logging
import subprocess
from pathlib import Path
from uuid import uuid4

from config import (
    SANDBOX_CPUS,
    SANDBOX_IMAGE,
    SANDBOX_MEMORY,
    SANDBOX_PIDS_LIMIT,
    SANDBOX_TIMEOUT,
)

logger = logging.getLogger(__name__)


def execute_in_sandbox(
    working_directory: str, file_path: str, args: list[str] | None = None
) -> str:

    base = Path(working_directory).resolve()
    target = (base / file_path).resolve()

    if not target.is_relative_to(base):
        return "Error: Cannot execute files outside the working directory."

    if not target.is_file():
        return f"Error: '{file_path}' is not a file."

    if target.suffix != ".py":
        return f"Error: '{file_path}' is not a Python file."

    relative_path = target.relative_to(base)

    container_name = f"ai-agent-{uuid4().hex}"

    command = [
        "docker",
        "run",
        "--rm",
        "--name",
        container_name,
        "--pull",
        "never",
        "--network",
        "none",
        "--memory",
        SANDBOX_MEMORY,
        "--memory-swap",
        SANDBOX_MEMORY,
        "--cpus",
        SANDBOX_CPUS,
        "--pids-limit",
        str(SANDBOX_PIDS_LIMIT),
        "--read-only",
        "--cap-drop",
        "ALL",
        "--security-opt",
        "no-new-privileges",
        "--mount",
        f"type=bind,source={base},target=/workspace,readonly",
        SANDBOX_IMAGE,
        f"/workspace/{relative_path.as_posix()}",
    ]

    if args:
        command.extend(args)

    try:
        logger.info("Starting sandbox execution.")

        result = subprocess.run(
            command, capture_output=True, text=True, timeout=SANDBOX_TIMEOUT
        )

        return (
            f"STDOUT:\n{result.stdout}\n"
            f"STDERR:\n{result.stderr}\n"
            f"Exit code: {result.returncode}"
        )

    except subprocess.TimeoutExpired:
        logger.warning("Sandbox execution timed out.")

        return f"Error: Execution timed out after {SANDBOX_TIMEOUT} seconds."

    except FileNotFoundError:
        return "Error: Docker is not installed or unavailable."

    except (OSError, UnicodeError):
        return "Error: Sandbox execution failed."

    finally:
        try:
            subprocess.run(
                ["docker", "rm", "-f", container_name], capture_output=True, timeout=10
            )

        except (OSError, subprocess.TimeoutExpired):
            logger.warning("Sandbox cleanup could not be confirmed.")
