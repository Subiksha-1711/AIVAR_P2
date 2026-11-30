
from workflow.orchestrator import resume_workflow


project_idea = """
Build a Library Management System using Python and MySQL.

The system supports four operations:
1. Add Book
2. Register Student
3. Borrow Book
4. Return Book

Use Python for the application and MySQL for database storage.
"""

print("\nStarting Resume Workflow Test...\n")

result = resume_workflow(project_idea)

print("\n========== WORKFLOW RESULT ==========\n")

print(result)
