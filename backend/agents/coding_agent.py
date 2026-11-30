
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

    important_design = f"""
APPROVED ARCHITECTURE:

{extract_sections(design_document, [1], 2)[:2500]}

APPROVED DATA FLOW:

{extract_sections(design_document, [2], 2)[:2500]}

APPROVED DATABASE DESIGN:

{extract_sections(design_document, [3], 2)[:2500]}

APPROVED PROJECT STRUCTURE:

{extract_sections(design_document, [4], 2)[:3500]}
"""

    system_prompt = """
You are a professional Python Software Coding Agent.

Generate a complete Python application for any project
based on the supplied project idea, SRS and technical design.

RULES:

1. Support any project domain.
2. Derive features only from the approved SRS.
3. Follow the approved technical design.
4. Use Python for all application source files.
5. Use the database specified in the design.
6. Use parameterized SQL queries.
7. Separate UI, business logic and database responsibilities.
8. Keep code beginner-friendly and modular.
9. Handle errors safely.
10. Never hardcode passwords or API keys.
11. Use environment variables for sensitive configuration.
12. Generate all necessary files to make the application runnable.
13. Include an entry-point file.
14. Include database initialization when required.
15. Support nested folders and Python packages.
16. Use relative file paths in FILE headers.
17. Include __init__.py files when needed.
18. Use correct Python imports.
19. Never use paths outside the generated project.
20. Do not generate frontend code in other languages.
21. Do not generate test files or documentation.

OUTPUT FORMAT:

For every Python file, use exactly:

FILE: relative/path/filename.py

```python
complete source code
```

Generate all necessary Python files.
Do not include explanations outside file sections.
"""

    user_prompt = f"""
PROJECT IDEA:

{project_idea}

APPROVED REQUIREMENTS:

{important_srs}

APPROVED TECHNICAL DESIGN:

{important_design}

Generate the complete Python application.
"""

    result = generate_response(
        system_prompt,
        user_prompt,
        max_tokens=2500
    )

    return result
