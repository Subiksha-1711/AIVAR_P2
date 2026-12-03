
from pathlib import Path
import shutil

from workflow.orchestrator import save_test_files, PROJECT_DIR

test_code = (
    "FILE: test_saving_check/test_alpha.py\n"
    "```python\n"
    "import unittest\n"
    "class TestAlpha(unittest.TestCase):\n"
    "    def test_addition(self):\n"
    "        self.assertEqual(2 + 3, 5)\n"
    "```\n"
    "FILE: test_saving_check/test_beta.py\n"
    "```python\n"
    "import unittest\n"
    "class TestBeta(unittest.TestCase):\n"
    "    def test_string(self):\n"
    "        self.assertEqual('hello'.upper(), 'HELLO')\n"
    "```\n"
)

folder = PROJECT_DIR / "test_saving_check"

if folder.exists():
    raise FileExistsError("Temporary test folder already exists.")

try:
    saved = save_test_files(test_code)

    print("\nReturned files:", saved)

    for filename in saved:
        path = PROJECT_DIR / filename
        assert path.exists(), f"Missing file: {filename}"
        compile(path.read_text(encoding="utf-8"), filename, "exec")

    print("\nSUCCESS: Both test files were saved and validated.")

finally:
    if folder.exists():
        shutil.rmtree(folder)
        print("Temporary test folder cleaned up.")
