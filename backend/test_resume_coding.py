
from pathlib import Path

from agents.coding_agent import generate_code
from tools.code_manager import save_generated_files


OUTPUT_DIR = Path("outputs")

project_idea = """
Build a Library Management System using Python and MySQL.

The system should support:
1. Adding books
2. Registering students
3. Borrowing books
4. Returning books
"""

srs_document = (
    OUTPUT_DIR / "requirements.md"
).read_text(encoding="utf-8")

design_document = (
    OUTPUT_DIR / "technical_design.md"
).read_text(encoding="utf-8")

print("\nGenerating Python application...\n")

generated_code = generate_code(
    project_idea,
    srs_document,
    design_document
)

Path("outputs/coding_agent_raw_response.txt").write_text(
    generated_code,
    encoding="utf-8"
)

print("\n========== CODING AGENT RESPONSE ==========\n")
print(generated_code[:5000])

if "FILE:" not in generated_code:
    print("\nExpected Python file sections were not found.")
else:
    save_generated_files(generated_code)
    print("\nCoding Agent completed successfully.")