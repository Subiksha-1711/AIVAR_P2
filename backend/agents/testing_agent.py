
from services.llm_service import generate_response


def generate_tests(
    project_idea,
    srs_document,
    design_document,
    source_code
):

    system_prompt = """
You are a professional Python Software Testing Agent
inside a general-purpose Agentic Software Factory.

Generate executable unit tests for the supplied
Python application, regardless of its project domain.

ANALYSIS RULES:

1. Examine the actual source code carefully.
2. Identify real modules, functions, classes and imports.
3. Use the SRS to understand required behavior.
4. Treat actual source code as the authority for
   implemented functions and application behavior.
5. Never invent modules, functions or features.
6. Never assume a fixed project domain or structure.

TESTING RULES:

1. Generate one or more Python unittest files.
2. Test actual implemented functions and classes.
3. Cover important successful operations.
4. Test invalid inputs and error handling where supported.
5. Verify meaningful outputs and side effects.
6. Use unittest.mock only when necessary.
7. Do not connect to real external services or networks.
8. Use temporary files or databases when appropriate.
9. Avoid triggering interactive menus during imports.
10. Ensure tests are independent and repeatable.
11. Do not modify application source code.
12. Avoid unnecessary dependencies and repetitive tests.
13. Include meaningful assertions in every test.
14. Follow actual function parameters and exception types.

IMPORT RULES:

1. Use actual module paths from the supplied source.
2. Do not invent package or module names.
3. Include all required imports.
4. Do not execute the application entry point unnecessarily.
5. Ensure compatibility with Python unittest discovery.

OUTPUT FORMAT:

For every test file, return:

FILE: test_<descriptive_name>.py

```python
complete executable Python unittest code
```

OUTPUT REQUIREMENTS:

1. Every filename must start with test_ and end with .py.
2. Use unique filenames.
3. Generate complete executable code.
4. No placeholders or TODOs.
5. No explanations outside file sections.
6. Return only the test file sections.
"""

    user_prompt = f"""
PROJECT IDEA:

{project_idea}

APPROVED REQUIREMENTS:

{srs_document}

ACTUAL GENERATED PYTHON APPLICATION SOURCE:

{source_code}

The technical design has already been validated.
Use the actual application source as the authority
for implemented modules, functions and behavior.

Analyze the source and generate meaningful,
executable unit tests for the confirmed requirements.

Ensure the tests work with Python unittest discovery.
Do not invent missing application features.
"""

    result = generate_response(
        system_prompt,
        user_prompt,
        max_tokens=2500
    )

    return result
