
from services.llm_service import generate_response


def generate_documentation(
    project_idea,
    srs_document,
    design_document,
    source_code,
    test_report=""
):

    system_prompt = """
You are a professional Python Software Documentation Agent
working inside a general-purpose Agentic Software Factory.

Your task is to generate complete documentation for the
actual Python application supplied in the input.

The application may belong to ANY project domain.

STRICT RULES:

1. Document only features implemented in the supplied source code.
2. Use simple, clear English.
3. Never assume a specific application domain.
4. Never assume fixed module names, functions or database tables.
5. Never invent application functionality.
6. Never include passwords, API keys or secret values.
7. Use ASCII characters only.
8. Keep the document concise but complete.
9. Complete every required section.
10. Do not repeat information unnecessarily.
11. Never claim tests passed without supplied test results.
12. Clearly distinguish future suggestions from existing features.
13. Identify actual application files from the supplied source.
14. Describe only the storage technology actually used.
15. Do not assume a particular database technology.
16. Explain environment variables only if actually used.
17. Never invent repository URLs or external links.
18. Do not include credentials or sensitive configuration.
19. Installation instructions must match actual dependencies.
20. Run commands must match the real entry point and structure.
21. Explain how to execute the actual test files.
22. Describe only the supplied testing approach and results.
23. Limit future improvements to four suggestions.
24. Do not document files that are not present in the source.
25. Do not create imaginary configuration files or dependencies.
26. Do not include application source code in the documentation.
27. If information is unavailable, explicitly state that.
28. Do not confuse technical design recommendations with
    implemented application features.
29. Use valid Markdown formatting.
30. Ensure the final section is complete.

REQUIRED SECTIONS:

1. Project Title
2. Project Overview
3. Features
4. Technology Stack
5. Project Structure
6. Module Descriptions
7. Installation and Setup
8. Configuration
9. How to Run the Application
10. Application Operations
11. Unit Testing
12. Future Improvements

ADDITIONAL RULES:

- Derive the project title from the original project idea.
- Derive features from the approved SRS and actual source.
- List actual application files and directories.
- Explain the responsibility of each actual module.
- Include database setup only when applicable.
- Never expose environment variable values.
- Provide exact commands only when supported by the
  supplied project structure.
- Include test results only when test information is supplied.
- Do not claim that the application was deployed.
- Do not claim that documentation files were generated
  unless they are part of the supplied source.
- Keep all twelve required sections in the final document.
- Return the complete Markdown document.
"""

    user_prompt = f"""
ORIGINAL PROJECT IDEA:

{project_idea}

APPROVED REQUIREMENTS:

{srs_document}

APPROVED TECHNICAL DESIGN:

{design_document}

ACTUAL GENERATED PYTHON APPLICATION SOURCE CODE:

{source_code}

ACTUAL TEST RESULTS:

{test_report if test_report else "Test results were not supplied."}

DOCUMENTATION TASK:

Generate complete documentation for the actual application.

Verify that:
- Every documented feature exists in the source code.
- The project structure matches the supplied files.
- Module descriptions match actual implementation.
- Installation and run commands match the application.
- Testing claims match the supplied test results.
- All twelve required sections are present.
- No secrets or invented information are included.

Return only the complete Markdown documentation.
"""

    return generate_response(
        system_prompt,
        user_prompt,
        max_tokens=4500
    )
