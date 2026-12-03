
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

def apply_debugged_files(debugging_report):

    pattern = (
        r"FILE:\s*([a-zA-Z0-9_./\\-]+\.py)"
        r"\s*```python\s*(.*?)```"
    )

    matches = re.findall(
        pattern,
        debugging_report,
        re.DOTALL
    )

    if not matches:
        if "NO FILES REQUIRE CORRECTION" in debugging_report:
            print("Debugging Agent found no files to correct.")
            return [], None

        raise ValueError(
            "No valid corrected Python files found in debugging report."
        )

    validated_files = []
    seen_filenames = set()

    # STEP 1: Validate every corrected file.

    for filename, code in matches:

        normalized_name = filename.replace("\\", "/")
        relative_path = Path(normalized_name)
        windows_path = PureWindowsPath(filename)

        if (
            relative_path.is_absolute()
            or windows_path.is_absolute()
            or windows_path.drive
            or ".." in relative_path.parts
        ):
            raise ValueError(
                f"Unsafe correction path: {filename}"
            )

        if relative_path.suffix.lower() != ".py":
            raise ValueError(
                f"Only Python files are allowed: {filename}"
            )

        if relative_path.name.startswith("test_"):
            raise ValueError(
                f"Debugging Agent cannot modify test files: {filename}"
            )

        if normalized_name.lower() in seen_filenames:
            raise ValueError(
                f"Duplicate corrected file: {filename}"
            )

        if not code.strip():
            raise ValueError(
                f"Empty corrected file: {filename}"
            )

        compile(code, normalized_name, "exec")

        target_path = OUTPUT_DIR / relative_path

        if not target_path.resolve().is_relative_to(
            OUTPUT_DIR.resolve()
        ):
            raise ValueError(
                f"Correction path escapes project: {filename}"
            )

        if not target_path.is_file():
            raise FileNotFoundError(
                f"Existing project file not found: {filename}"
            )

        seen_filenames.add(normalized_name.lower())

        validated_files.append(
            (relative_path, code)
        )

    print(
        f"\nCorrection validation successful: "
        f"{len(validated_files)} files."
    )

    # STEP 2: Create a backup directory.

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")

    backup_dir = (
        OUTPUT_PARENT
        / "debug_backups"
        / f"repair_{timestamp}"
    )

    backup_dir.mkdir(
        parents=True,
        exist_ok=False
    )

    original_files = []

    try:

        # STEP 3: Back up all affected files.

        for relative_path, code in validated_files:

            target_path = OUTPUT_DIR / relative_path

            backup_path = backup_dir / relative_path

            backup_path.parent.mkdir(
                parents=True,
                exist_ok=True
            )

            shutil.copy2(
                target_path,
                backup_path
            )

            original_files.append(
                (target_path, backup_path)
            )

        # STEP 4: Apply corrected files.

        applied_files = []

        for relative_path, code in validated_files:

            target_path = OUTPUT_DIR / relative_path

            temporary_path = target_path.with_suffix(
                target_path.suffix + ".tmp"
            )

            try:

                temporary_path.write_text(
                    code.strip() + "\n",
                    encoding="utf-8"
                )

                temporary_path.replace(target_path)

            finally:

                if temporary_path.exists():
                    temporary_path.unlink()

            applied_files.append(
                relative_path.as_posix()
            )

        print("\nCorrected files applied successfully.")

        for filename in applied_files:
            print(f"Updated: {filename}")

        print(f"\nOriginal files backed up at: {backup_dir}")

        return applied_files, backup_dir

    except Exception:

        # STEP 5: Restore original files if an update fails.

        for target_path, backup_path in original_files:

            if backup_path.exists():
                shutil.copy2(
                    backup_path,
                    target_path
                )

        raise
