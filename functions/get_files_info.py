from pathlib import Path


def get_files_info(working_directory: str, directory: str = ".") -> str:

    base = Path(working_directory).resolve()
    target = (base / directory).resolve()

    if not target.is_relative_to(base):
        return "Error: Cannot access outside the working directory."

    if not target.is_dir():
        return f"Error: '{directory}' is not a directory."

    results = []

    for item in target.iterdir():
        if not item.resolve().is_relative_to(base):
            continue

        results.append(
            f"- {item.name}: "
            f"file_size={item.stat().st_size} bytes, "
            f"is_dir={item.is_dir()}"
        )

    return "\n".join(results)


if __name__ == "__main__":
    print(get_files_info("calculator", "."))
