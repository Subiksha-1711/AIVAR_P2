
import re
import shutil
from datetime import datetime
from pathlib import Path, PureWindowsPath


OUTPUT_DIR = (
    Path(__file__).resolve().parent.parent
    / "outputs"
    / "generated_project"
)

OUTPUT_PARENT = OUTPUT_DIR.parent


def save_generated_files(generated_code):

    pattern = (
        r"FILE:\s*([a-zA-Z0-9_./\\-]+\.py)"
        r"\s*```python\s*(.*?)```"
    )

    matches = re.findall(
        pattern,
        generated_code,
        re.DOTALL
    )

    if not matches:
        raise ValueError("No Python files found in generated output.")

    validated_files = []
    seen_filenames = set()

    # STEP 1: Validate all generated files.

    for filename, code in matches:

        normalized_name = filename.replace("\\", "/")
        file_path = Path(normalized_name)
        windows_path = PureWindowsPath(filename)

        if (
            file_path.is_absolute()
            or windows_path.is_absolute()
            or windows_path.drive
            or ".." in file_path.parts
        ):
            raise ValueError(f"Invalid file path: {filename}")

        if not normalized_name.endswith(".py"):
            raise ValueError(f"Only Python files are allowed: {filename}")

        if normalized_name.lower() in seen_filenames:
            raise ValueError(f"Duplicate filename: {filename}")

        if not code.strip():
            raise ValueError(f"Empty Python file: {filename}")

        # Check Python syntax before saving.
        compile(code, normalized_name, "exec")

        seen_filenames.add(normalized_name.lower())

        validated_files.append(
            (normalized_name, code)
        )

    print(f"Validation successful: {len(validated_files)} Python files.")

    # STEP 2: Create a staging directory.

    staging_dir = OUTPUT_PARENT / "generated_project_staging"

    if staging_dir.exists():
        raise FileExistsError(
            f"Staging directory already exists: {staging_dir}"
        )

    staging_dir.mkdir(parents=True)

    try:

        # STEP 3: Write all files into staging.

        for filename, code in validated_files:

            file_path = staging_dir / filename

            file_path.parent.mkdir(
                parents=True,
                exist_ok=True
            )

            file_path.write_text(
                code.strip() + "\n",
                encoding="utf-8"
            )

        # STEP 4: Preserve the previous project.

        backup_dir = None

        if OUTPUT_DIR.exists():

            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

            backup_dir = (
                OUTPUT_PARENT
                / f"generated_project_previous_{timestamp}"
            )

            OUTPUT_DIR.rename(backup_dir)

        # STEP 5: Install the newly generated project.

        try:

            staging_dir.rename(OUTPUT_DIR)

        except Exception:

            # Restore the previous project if installation fails.

            if backup_dir and backup_dir.exists():
                backup_dir.rename(OUTPUT_DIR)

            raise

        print("\nGenerated project saved successfully.")

        if backup_dir:
            print(f"Previous project preserved at: {backup_dir}")

        saved_files = [
            filename for filename, code in validated_files
        ]

        for filename in saved_files:
            print(f"Saved: {filename}")

        print(f"\nTotal files saved: {len(saved_files)}")

        return saved_files

    except Exception:

        # Remove incomplete staging files.

        if staging_dir.exists():
            shutil.rmtree(staging_dir)

        raise
