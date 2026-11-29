from pathlib import Path

from config import MAX_CHARS


def get_file_content(working_directory: str, file_path: str) -> str:

    try:
        base = Path(working_directory).resolve()
        target = (base / file_path).resolve()

        if not target.is_relative_to(base):
            return "Error: Cannot access outside the working directory."

        if not target.is_file():
            return f"Error: '{file_path}' is not a file."

        with open(target, encoding="utf-8") as file:
            read_file = file.read(MAX_CHARS + 1)

        if len(read_file) > MAX_CHARS:
            read_file = read_file[:MAX_CHARS]

            read_file += f'\n[File "{file_path}" truncated at {MAX_CHARS} characters]'

        return read_file

    except (OSError, UnicodeError) as e:
        return f"Error reading file: {e}"
