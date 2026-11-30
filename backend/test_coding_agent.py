
from pathlib import Path

from agents.coding_agent import generate_code
from tools.code_manager import save_generated_files


project_idea = """
Build a Library Management System using Python and MySQL.

The system should support adding books, registering students,
borrowing books and returning books.
"""


# Load approved documents
output_dir = Path("outputs")

srs_path = output_dir / "requirements.md"
design_path = output_dir / "technical_design.md"

if not srs_path.exists():
    raise FileNotFoundError("Approved SRS not found.")

if not design_path.exists():
    raise FileNotFoundError("Approved Technical Design not found.")

srs_document = srs_path.read_text(encoding="utf-8")
design_document = design_path.read_text(encoding="utf-8")


# Generate application code
print("\nGenerating Python Application...\n")

generated_code = generate_code(
    project_idea,
    srs_document,
    design_document
)


# Display generated output
print("\n========== GENERATED APPLICATION ==========\n")
print(generated_code)


# Save generated files
print("\n========== SAVING GENERATED FILES ==========\n")

saved_files = save_generated_files(generated_code)


print("\n========== CODING COMPLETED ==========")
print("Files generated:", len(saved_files))
