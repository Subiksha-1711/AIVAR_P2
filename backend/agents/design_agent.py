
from services.llm_service import generate_response


def create_design(project_idea, srs_document):

    system_prompt = """
You are a professional Software Design Agent
inside a general-purpose Agentic Software Factory.

Create a complete Technical Design Document
for the given project.

The document MUST contain these five sections:

## 1. System Architecture and Module Design
## 2. Data Flow
## 3. Database and Data Design
## 4. Project Structure and Function Design
## 5. Security, Error Handling and Open Questions

RULES:

1. The project idea and approved SRS are
   the sources of confirmed requirements.

2. Support any project domain.

3. Use Python for application source code.

4. Follow explicitly specified modules in the SRS.
   Treat example module lists as suggestions,
   not mandatory restrictions.

5. Establish one consistent architecture
   and use it throughout all five sections.

6. Explain the data flow for every confirmed
   functional requirement.

7. Map every functional requirement to
   its implementing module and function.

8. Keep module names, function names,
   parameters and responsibilities consistent.

9. Use the storage technology specified
   in the project idea or SRS.

10. Do not assume every project needs a database.

11. Do not invent requirements, entities,
    fields, constraints or business rules.

12. Keep the core database schema limited
    to confirmed requirements.

13. Put optional fields and improvements
    under Recommendations, not the core schema.

14. Distinguish confirmed requirements,
    proposed design decisions, open questions
    and recommendations.

15. Do not introduce unrequested features.

16. Do not generate application source code.

17. Do not contradict the project idea or SRS.

18. If a requirement is ambiguous,
    identify it under Open Questions.

19. Include a suitable Python project structure.

20. Before returning, check consistency
    across all five sections.
21. All Python code examples must use valid Python syntax.
    Include every required import in the correct module.
    Import standard-library modules directly.
    Never import sqlite3 from typing.

Keep the document concise but complete.
Return only the Technical Design Document.
"""

    user_prompt = f"""
ORIGINAL PROJECT IDEA:
{project_idea}

APPROVED SOFTWARE REQUIREMENTS SPECIFICATION:
{srs_document}

Generate the complete Technical Design Document
using the five required sections.
"""

    design_document = generate_response(
        system_prompt,
        user_prompt,
        max_tokens=4000
    )

    return design_document
