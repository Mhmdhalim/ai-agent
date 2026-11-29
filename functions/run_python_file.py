import subprocess
import sys
from pathlib import Path


def run_python_file(
    working_directory: str, file_path: str, args: list[str] | None = None
) -> str:

    try:
        base = Path(working_directory).resolve()
        target = (base / file_path).resolve()

        if not target.is_relative_to(base):
            return "Error: Cannot execute files outside the working directory."

        if not target.is_file():
            return f"Error: '{file_path}' is not a file."

        if target.suffix != ".py":
            return f"Error: '{file_path}' is not a Python file."

        command = [sys.executable, str(target)]

        if args:
            command.extend(args)

        result = subprocess.run(
            command, cwd=base, capture_output=True, text=True, timeout=30
        )

        return (
            f"STDOUT:\n{result.stdout}\n"
            f"STDERR:\n{result.stderr}\n"
            f"Exit code: {result.returncode}"
        )

    except subprocess.TimeoutExpired:
        return "Error: Execution timed out after 30 seconds."

    except (OSError, UnicodeError) as e:
        return f"Error executing file: {e}"
