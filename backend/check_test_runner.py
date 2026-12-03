
import shutil

from workflow.orchestrator import run_unit_tests, PROJECT_DIR

test_file = PROJECT_DIR / "test_runner_check.py"

test_file.write_text(
    """
import unittest

class TestRunnerCheck(unittest.TestCase):
    def test_addition(self):
        self.assertEqual(2 + 3, 5)

    def test_string(self):
        self.assertEqual("hello".upper(), "HELLO")

if __name__ == "__main__":
    unittest.main()
""",
    encoding="utf-8"
)

try:
    success, report = run_unit_tests()

    print("\nTest execution successful:", success)

    if not success:
        raise RuntimeError("Unit test execution failed.")

    print("\nSUCCESS: run_unit_tests() executed the tests.")

finally:
    if test_file.exists():
        test_file.unlink()
        print("Temporary test file cleaned up.")
