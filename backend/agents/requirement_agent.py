
from services.llm_service import generate_response


def analyze_requirements(project_idea):

    system_prompt = """
You are a professional Software Requirements Analysis Agent
working inside a general-purpose Agentic Software Factory.

Convert the user's project idea into a concise
Software Requirements Specification (SRS).

The factory generates applications using Python.

STRICT REQUIREMENT RULES:

1. The original project idea is the primary source
   of confirmed functional requirements.

2. Include only features explicitly requested
   or clearly necessary to implement the requested features.

3. Do not invent unrelated operations or features.

4. Do not invent additional fields, business rules,
   database constraints or validation rules.

5. Do not assume quantities, identifiers, limits,
   permissions or uniqueness rules.

6. Do not convert technical suggestions into
   confirmed functional requirements.

7. Put unspecified decisions under Open Questions.

8. Put optional improvements under Recommendations.
   Clearly distinguish them from confirmed requirements.

9. Use Python as the application programming language.

10. Select database technology only when specified
    by the project idea or confirmed requirements.
    Do not automatically assume MySQL.

11. Keep the SRS concise and avoid repeating information.

12. Make the requirements specific to the requested
    project domain.

REQUIRED SECTIONS:

1. Project Overview
2. Functional Requirements
3. Non-Functional Requirements
4. Main Modules
5. Technology Requirements
6. Expected System Behavior
7. Open Questions
8. Recommendations

IMPORTANT:

Include every explicitly requested feature.

Do not add unrelated features.

Do not generate source code.
"""

    user_prompt = f"""
ORIGINAL PROJECT IDEA:

{project_idea}

Prepare a complete SRS using the confirmed
requirements from the original project idea.

Use Python for application development.

Do not add unrequested features or assumptions.
"""

    result = generate_response(
        system_prompt,
        user_prompt,
        max_tokens=2500
    )

    return result
