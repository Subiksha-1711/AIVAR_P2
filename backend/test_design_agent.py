
from pathlib import Path

from agents.design_agent import create_design
from tools.design_checker import check_design


project_idea = """
Build a Library Management System using Python and MySQL.

The system should support adding books, registering students,
borrowing books and returning books.
"""


# Load the existing SRS document
srs_path = Path("outputs/requirements.md")

if not srs_path.exists():
    raise FileNotFoundError(
        "SRS document not found. Run the requirement workflow first."
    )

srs_document = srs_path.read_text(encoding="utf-8")


# Generate technical design
print("\nGenerating Technical Design...\n")

design_document = create_design(
    project_idea,
    srs_document
)


# Display generated design
print("\n========== SOFTWARE DESIGN ==========\n")
print(design_document)


# Validate design locally
print("\n========== LOCAL DESIGN CHECK ==========\n")

is_valid = check_design(design_document)


# Save only if basic checks pass
if is_valid:

    output_path = Path("outputs/technical_design.md")

    output_path.write_text(
        design_document,
        encoding="utf-8"
    )

    print("\nDesign document saved successfully.")

else:

    print("\nDesign document was NOT saved.")
    print("Please correct the design before proceeding.")
