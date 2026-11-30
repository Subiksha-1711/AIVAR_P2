
from workflow.orchestrator import run_workflow


project_idea = """
Build a Library Management System using Python and MySQL.

The system should support:
1. Adding books
2. Registering students
3. Borrowing books
4. Returning books
"""


result = run_workflow(project_idea)


print("\n========== FINAL WORKFLOW RESULT ==========\n")

print(result)
