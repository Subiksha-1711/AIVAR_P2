
import re
from pathlib import Path


OUTPUT_DIR = (
    Path(__file__).resolve().parent.parent
    / "outputs"
    / "generated_project"
)


def save_generated_files(generated_code, clear_existing=True):

    pattern = r"FILE:\s*([a-zA-Z0-9_./\\-]+\.py)\s*```python\s*(.*?)```"

    matches = re.findall(
        pattern,
        generated_code,
        re.DOTALL
    )

    if not matches:
        raise ValueError(
            "No Python files found in generated output."
        )

    seen_filenames = set()

    validated_files = []

    for filename, code in matches:

        normalized_name = filename.replace("\\", "/")
        file_path = Path(normalized_name)

        if file_path.is_absolute() or ".." in file_path.parts:
            raise ValueError(
                f"Invalid file path: {filename}"
            )

        if not normalized_name.endswith(".py"):
            raise ValueError(
                f"Only Python files are allowed: {filename}"
            )

        if normalized_name in seen_filenames:
            raise ValueError(
                f"Duplicate filename: {filename}"
            )

        if not code.strip():
            raise ValueError(
                f"Empty Python file: {filename}"
            )

        seen_filenames.add(normalized_name)

        validated_files.append(
            (normalized_name, code)
        )

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

        # Remove old files only when starting a fresh generation.
    if clear_existing:
        for old_file in OUTPUT_DIR.rglob("*.py"):
            if old_file.is_file():
                old_file.unlink()
    saved_files = []

    for filename, code in validated_files:

        file_path = OUTPUT_DIR / filename

        file_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        file_path.write_text(
            code.strip() + "\n",
            encoding="utf-8"
        )

        saved_files.append(filename)

        print(f"Saved: {filename}")

    print(
        f"\nTotal files saved: {len(saved_files)}"
    )

    return saved_files
