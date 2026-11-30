
from pathlib import Path
from tools.design_checker import check_design


design_path = Path("outputs/technical_design.md")

if not design_path.exists():
    raise FileNotFoundError("Technical design document not found.")

design_document = design_path.read_text(encoding="utf-8")

print("\n========== TESTING DESIGN CHECKER ==========\n")

is_valid = check_design(design_document)

if is_valid:
    print("\nDesign passed all local checks.")
else:
    print("\nDesign contains issues that need correction.")
