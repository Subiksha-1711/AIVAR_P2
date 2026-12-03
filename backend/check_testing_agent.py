
from pathlib import Path

from agents.testing_agent import generate_tests

OUTPUT_DIR = Path("outputs")
PROJECT_DIR = OUTPUT_DIR / "generated_project"

project_idea = "Build a Python-based Student Task Manager application."

srs_document = (OUTPUT_DIR / "requirements.md").read_text(
    encoding="utf-8"
)

design_document = (OUTPUT_DIR / "technical_design.md").read_text(
    encoding="utf-8"
)

source_parts = []

for file_path in sorted(PROJECT_DIR.rglob("*.py")):

    if "__pycache__" in file_path.parts:
        continue

    relative_path = file_path.relative_to(PROJECT_DIR)

    content = file_path.read_text(encoding="utf-8")

    source_parts.append(
        f"FILE: {relative_path}\n```python\n{content}\n```"
    )

source_code = "\n\n".join(source_parts)

print("Application source files:", len(source_parts))
print("Calling Testing Agent...\n")

test_code = generate_tests(
    project_idea,
    srs_document,
    design_document,
    source_code
)

if not test_code or not test_code.strip():
    raise ValueError("Testing Agent returned empty output.")

output_file = OUTPUT_DIR / "testing_agent_test.md"

output_file.write_text(
    test_code,
    encoding="utf-8"
)

print("\nTesting Agent completed successfully.")
print("Generated output:", output_file)
print("\nGenerated response:\n")
print(test_code)
