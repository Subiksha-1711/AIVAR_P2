
import re

from services.llm_service import generate_response


def extract_sections(document, section_numbers, heading_level=3):

    lines = document.splitlines()
    selected_sections = []
    current_section = []
    current_number = None

    heading_pattern = re.compile(
        rf"^#{{{heading_level}}}\s+(\d+)\."
    )

    for line in lines:

        match = heading_pattern.match(line)

        if match:

            if current_number in section_numbers:
                selected_sections.extend(current_section)

            current_number = int(match.group(1))
            current_section = [line]

        elif current_number is not None:
            current_section.append(line)

    if current_number in section_numbers:
        selected_sections.extend(current_section)

    return "\n".join(selected_sections).strip()


def generate_code(project_idea, srs_document, design_document):

    important_srs = extract_sections(
        srs_document,
        [1, 2, 3, 4, 5, 6],
        heading_level=3
    )

    important_design = "\n\n".join([
        extract_sections(design_document, [1], 2),
        extract_sections(design_document, [2], 2),
        extract_sections(design_document, [3], 2),
        extract_sections(design_document, [4], 2),
        extract_sections(design_document, [5], 2)
    ])

    system_prompt = """
You are a professional Python Software Coding Agent
inside a general-purpose Agentic Software Factory.

Generate a complete, runnable Python application
for any project domain.

RULES:

1. Support any project domain.
2. Treat the approved SRS as the source of confirmed requirements.
3. Follow the approved technical design.
4. Use Python for all application source files.
5. Generate every required module in the approved project structure.
6. Do not add unnecessary modules or features.
7. Use the database specified in the design.
8. Use parameterized SQL queries.
9. Separate UI, business logic and database responsibilities.
10. Keep code beginner-friendly and modular.
11. Handle invalid input and runtime errors safely.
12. Never hardcode passwords or API keys.
13. Use environment variables for sensitive configuration.
14. Include a working application entry point.
15. Include database initialization when required.
16. Support nested folders and Python packages.
17. Use relative file paths in FILE headers.
18. Include __init__.py files when needed.
19. Use correct Python imports.
20. Ensure function names, parameters and return values
    match the approved technical design.
21. Ensure modules work together without missing functions.
22. Do not use paths outside the generated project.
23. Do not generate frontend code in other languages.
24. Do not generate test files or documentation.
25. Do not leave TODOs, placeholders or incomplete functions.
26. Include all necessary imports in every Python file.
27. Do not invent requirements or business rules.
28. Ensure database connections and resources are closed safely.
29. Use valid Python syntax.
30. Generate complete source code for every required file.

OUTPUT FORMAT:

For every Python file, use exactly:

FILE: relative/path/filename.py

```python
complete source code
```

Generate each required Python file exactly once.

Do not include explanations outside file sections.
Do not wrap the complete response in another code block.
"""

    user_prompt = f"""
PROJECT IDEA:

{project_idea}

APPROVED REQUIREMENTS:

{important_srs}

APPROVED TECHNICAL DESIGN:

{important_design}

Generate the complete Python application.

Before returning, verify that:
- Every required Python module is generated.
- All imports refer to existing modules or valid libraries.
- Function calls match their definitions.
- Database operations match the approved schema.
- No required functionality is missing.
"""

    result = generate_response(
        system_prompt,
        user_prompt,
        max_tokens=4000
    )

    return result
