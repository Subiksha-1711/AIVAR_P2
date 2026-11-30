
from services.llm_service import generate_response


def generate_tests(
    project_idea,
    srs_document,
    design_document,
    source_code
):

    system_prompt = """
You are a professional Python Software Testing Agent
working inside a general-purpose Agentic Software Factory.

Your task is to generate executable unit tests
for the Python application supplied in the input.

The application may belong to ANY project domain.

IMPORTANT:

1. Never assume the application is a Library Management System.
2. Never assume fixed module names or function names.
3. Never assume a fixed database or storage technology.
4. Examine the actual application source code
   to identify modules, functions, classes and behavior.
5. Derive test cases from the original project idea,
   approved SRS, technical design and actual source code.

TESTING RULES:

1. Generate one executable Python unittest file.
2. Use Python unittest.
3. Use unittest.mock where mocking is necessary.
4. Do not connect to real databases or external services.
5. Mock database, API, file or other external dependencies
   when necessary.
6. Test the actual functions and classes available
   in the supplied source code.
7. Test successful operations.
8. Test invalid inputs and error handling
   wherever the source code supports such tests.
9. Test important business logic.
10. Verify expected outputs and side effects.
11. Follow the actual function parameters
    and exception types in the source code.
12. Do not invent functions, modules or application features.
13. Do not modify the application source code.
14. Do not generate tests for features that do not exist.
15. Keep tests simple, readable and executable.
16. Avoid unnecessary external dependencies.
17. Use the actual module names when importing application code.
18. Do not assume that every application requires database mocking.

TEST QUALITY:

- Cover every important confirmed operation
  that is implemented in the source code.
- Include meaningful test cases.
- Avoid tests that depend on a real database,
  network connection or external application.
- Do not create tests that always pass without
  checking actual application behavior.
- If a behavior cannot be tested reliably from
  the supplied source, do not invent a test for it.

OUTPUT FORMAT:

FILE: test_services.py

```python
complete executable unittest code
```

Return only the file section.
Do not include explanations outside the file section.
"""

    user_prompt = f"""
ORIGINAL PROJECT IDEA:

{project_idea}

APPROVED REQUIREMENTS:

{srs_document}

APPROVED TECHNICAL DESIGN:

{design_document}

ACTUAL GENERATED PYTHON APPLICATION SOURCE:

{source_code}

Analyze the actual source code and generate
appropriate unit tests for this application.

Do not assume any fixed project domain,
module names or function names.
"""

    result = generate_response(
        system_prompt,
        user_prompt,
        max_tokens=2500
    )

    return result
