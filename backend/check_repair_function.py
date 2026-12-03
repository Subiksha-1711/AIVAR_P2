
from pathlib import Path
import shutil

from tools.code_manager import (
    OUTPUT_DIR,
    OUTPUT_PARENT,
    apply_debugged_files
)

test_file = OUTPUT_DIR / "repair_safety_check.py"

backup_root = OUTPUT_PARENT / "debug_backups"

original_code = "def calculate():\n    return 10\n"

corrected_code = "def calculate():\n    return 20\n"

test_file.write_text(
    original_code,
    encoding="utf-8"
)

report = """
FILE: repair_safety_check.py
```python
def calculate():
    return 20
```
"""

try:

    applied_files, backup_dir = apply_debugged_files(report)

    current_code = test_file.read_text(encoding="utf-8")

    saved_original = (
        backup_dir / "repair_safety_check.py"
    ).read_text(encoding="utf-8")

    assert applied_files == ["repair_safety_check.py"]
    assert current_code == corrected_code
    assert saved_original == original_code

    print("\nSUCCESS: Corrected code was applied.")
    print("SUCCESS: Original code was backed up.")

finally:

    if test_file.exists():
        test_file.unlink()

    if backup_root.exists():
        for folder in backup_root.glob("repair_*"):
            if (folder / "repair_safety_check.py").exists():
                shutil.rmtree(folder)

    print("Temporary test files cleaned up.")
