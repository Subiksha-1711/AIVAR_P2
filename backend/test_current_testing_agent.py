from pathlib import Path

from agents.testing_agent import generate_tests
from workflow.orchestrator import collect_source_code


OUTPUT_DIR = Path("outputs")
PROJECT_DIR = OUTPUT_DIR / "generated_project"

project_idea = """
Build a Library Management System using Python and MySQL.
The system supports adding books, registering students,
borrowing books and returning books.
"""

srs_document = (
    OUTPUT_DIR / "requirements.md"
).read_text(encoding="utf-8")

design_document = (
    OUTPUT_DIR / "technical_design.md"
).read_text(encoding="utf-8")

source_code = collect_source_code()

print("\nGenerating unit tests...\n")

test_code = generate_tests(
    project_idea,
    srs_document,
    design_document,
    source_code
)

print("\n========== GENERATED TESTS ==========\n")
print(test_code)

import re

match = re.search(
    r"FILE:\s*(test_[a-zA-Z0-9_]+\.py)\s*```python\s*(.*?)```",
    test_code,
    re.DOTALL
)

if not match:
    raise ValueError("Testing Agent did not generate a valid test file.")

test_path = PROJECT_DIR / match.group(1)

test_path.write_text(
    match.group(2).strip() + "\n",
    encoding="utf-8"
)

print("\nTest file saved:", test_path)