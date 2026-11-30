
from services.llm_service import generate_response
from tools.code_manager import save_generated_files

system_prompt = """
You are a Python application developer.

Generate ONLY these six missing Python files:
1. expense_tracker/config/__init__.py
2. expense_tracker/utils/__init__.py
3. expense_tracker/utils/validators.py
4. expense_tracker/utils/logger.py
5. expense_tracker/db/schema.py
6. expense_tracker/main.py

Requirements:
- validators.py must provide validate_amount, validate_date and validate_non_empty.
- validate_amount must reject zero, negative and invalid amounts.
- validate_date must parse YYYY-MM-DD and return datetime.date.
- logger.py must provide get_logger using Python logging.
- schema.py must provide initialize_database() and create the Expense table if it does not exist.
- Use the existing db.connector.get_connection() function.
- main.py must initialize the database and launch the CLI using run_cli().
- Use correct relative imports.
- Keep code simple and compatible with the existing project.
- Do not regenerate existing files.
- Do not generate tests or documentation.

Output each file exactly in this format:

FILE: relative/path.py
```python
complete source code
```

Generate all six files. No explanations.
"""

user_prompt = """
Complete the missing files for the existing Expense Tracker.

Database table:
Expense(
    expense_id INT AUTO_INCREMENT PRIMARY KEY,
    amount DECIMAL(10,2) NOT NULL,
    category VARCHAR(100) NOT NULL,
    date DATE NOT NULL,
    description TEXT
)

Existing database connector:
expense_tracker.db.connector.get_connection()

Existing CLI:
expense_tracker.ui.cli.run_cli()
"""

result = generate_response(
    system_prompt,
    user_prompt,
    max_tokens=2200
)

print("\n--- GENERATED FILES ---\n")
print(result)

saved = save_generated_files(
    result,
    clear_existing=False
)

print("\nNew files saved:", len(saved))
