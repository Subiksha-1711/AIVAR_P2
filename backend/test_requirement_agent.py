
from agents.requirement_agent import analyze_requirements
from tools.document_manager import save_document


project_idea = """
Build a Library Management System using Python and MySQL.

The system should support adding books, registering students,
borrowing books and returning books.
"""


print("\n========== REQUIREMENT ANALYSIS ==========\n")

srs_document = analyze_requirements(project_idea)

print(srs_document)

save_document("requirements.md", srs_document)


print("\n========== SRS GENERATION COMPLETED ==========\n")
