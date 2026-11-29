from pathlib import Path


def write_file(working_directory: str, file_path: str, content: str) -> str:
    try:
        base = Path(working_directory).resolve()
        target = (base / file_path).resolve()

        if not target.is_relative_to(base):
            return "Error: Cannot access outside the working directory."

        if target.is_dir():
            return f"Error: '{file_path}' is a directory."

        target.parent.mkdir(parents=True, exist_ok=True)

        with open(target, "w", encoding="utf-8") as file:
            written = file.write(content)

        return f'Successfully wrote to "{file_path}" ({written} characters written).'

    except (OSError, UnicodeError) as e:
        return f"Error writing file: {e}"
