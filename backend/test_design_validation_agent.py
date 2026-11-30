
from agents.design_validation_agent import validate_design
from tools.document_manager import OUTPUT_DIR, save_document


project_idea = """
Build a Library Management System using Python and MySQL.

The system should support adding books, registering students,
borrowing books and returning books.
"""


print("\n========== LOADING SAVED DOCUMENTS ==========\n")

srs_path = OUTPUT_DIR / "requirements.md"
design_path = OUTPUT_DIR / "technical_design.md"

if not srs_path.exists():
    raise FileNotFoundError("requirements.md was not found")

if not design_path.exists():
    raise FileNotFoundError("technical_design.md was not found")

srs_document = srs_path.read_text(encoding="utf-8")
design_document = design_path.read_text(encoding="utf-8")

print("SRS loaded successfully.")
print("Technical Design loaded successfully.")


print("\n========== DESIGN VALIDATION ==========\n")

validation_report = validate_design(
    project_idea,
    srs_document,
    design_document
)

print(validation_report)

save_document("validation_report.md", validation_report)


print("\n========== VALIDATION COMPLETED ==========\n")
