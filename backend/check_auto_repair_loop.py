
import shutil
import tempfile
from pathlib import Path

import tools.code_manager as code_manager
import workflow.orchestrator as orchestrator


original_output_dir = code_manager.OUTPUT_DIR
original_output_parent = code_manager.OUTPUT_PARENT
original_project_dir = orchestrator.PROJECT_DIR
original_debug_code = orchestrator.debug_code
original_save_document = orchestrator.save_document

temp_root = Path(
    tempfile.mkdtemp(
        prefix="repair_loop_check_",
        dir=original_output_parent
    )
)

project_dir = temp_root / "generated_project"
project_dir.mkdir()

try:

    # Create an intentionally incorrect application.

    (project_dir / "math_app.py").write_text(
        "def add(a, b):\n    return a - b\n",
        encoding="utf-8"
    )

    # Create a test that will initially fail.

    (project_dir / "test_math_app.py").write_text(
        "import unittest\n"
        "from math_app import add\n\n"
        "class TestMath(unittest.TestCase):\n"
        "    def test_add(self):\n"
        "        self.assertEqual(add(2, 3), 5)\n",
        encoding="utf-8"
    )

    # Redirect the workflow to the temporary project.

    code_manager.OUTPUT_DIR = project_dir
    code_manager.OUTPUT_PARENT = temp_root
    orchestrator.PROJECT_DIR = project_dir

    # Simulate a successful Debugging Agent response.

    def fake_debug_code(source_code, error_report):

        return """
FILE: math_app.py
```python
def add(a, b):
    return a + b
```
"""

    orchestrator.debug_code = fake_debug_code

    # Avoid creating real workflow documents.

    orchestrator.save_document = lambda *args: None

    print("Running automatic repair loop...\n")

    passed, report, history = (
        orchestrator.run_debugging_loop(
            False,
            "Simulated initial test failure.",
            max_attempts=2
        )
    )

    assert passed, "Tests did not pass after repair."
    assert len(history) == 1, "Expected exactly one repair."

    corrected_code = (
        project_dir / "math_app.py"
    ).read_text(encoding="utf-8")

    assert "return a + b" in corrected_code

    backup_path = (
        Path(history[0]["backup"]) / "math_app.py"
    )

    assert backup_path.exists()
    assert "return a - b" in backup_path.read_text(
        encoding="utf-8"
    )

    print("\nSUCCESS: Initial failure was detected.")
    print("SUCCESS: Correction was applied.")
    print("SUCCESS: Original file was backed up.")
    print("SUCCESS: Tests passed after correction.")

finally:

    code_manager.OUTPUT_DIR = original_output_dir
    code_manager.OUTPUT_PARENT = original_output_parent
    orchestrator.PROJECT_DIR = original_project_dir
    orchestrator.debug_code = original_debug_code
    orchestrator.save_document = original_save_document

    shutil.rmtree(temp_root, ignore_errors=True)

    print("\nTemporary project cleaned up.")
