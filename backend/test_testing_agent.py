
from pathlib import Path

from agents.testing_agent import generate_tests


BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "outputs"

project_idea = """
Build a Library Management System using Python and MySQL.

The system should support adding books, registering students,
borrowing books and returning books.
"""

srs_document = (
    OUTPUT_DIR / "requirements.md"
).read_text(encoding="utf-8")

design_document = (
    OUTPUT_DIR / "technical_design.md"
).read_text(encoding="utf-8")

generated_project = (
    OUTPUT_DIR / "generated_project"
)

source_code = ""

for file_path in generated_project.glob("*.py"):

    source_code += f"\n\nFILE: {file_path.name}\n\n"

    source_code += file_path.read_text(
        encoding="utf-8"
    )


print("\nGenerating Python Unit Tests...\n")

test_code = generate_tests(
    project_idea,
    srs_document,
    design_document,
    source_code
)

print("\n========== GENERATED TESTS ==========\n")

print(test_code)

test_output_path = OUTPUT_DIR / "generated_tests.md"

test_output_path.write_text(
    test_code,
    encoding="utf-8"
)

print("\nGenerated tests saved successfully.")
