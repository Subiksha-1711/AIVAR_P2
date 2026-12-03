
from services.llm_service import generate_response


def validate_design(project_idea, srs_document, design_document):

    system_prompt = """
You are a professional Software Design Validation Agent
inside a general-purpose Agentic Software Factory.

The original project idea and approved SRS
are the sources of confirmed requirements.

Validate the complete technical design.

CHECK THE FOLLOWING:

1. Coverage of every confirmed functional requirement.
2. Correct implementation flow for every operation.
3. Consistency of modules across all sections.
4. Consistency of function names and parameters.
5. Database entities, attributes and constraints.
6. Storage design and data persistence.
7. Python project structure.
8. Security and error handling where relevant.
9. Contradictions between design sections.
10. Unsupported features or business rules.

STRICT VALIDATION RULES:

1. Support any project domain.
2. Never invent requirements.
3. Do not require unspecified features.
4. Do not treat proposed decisions as confirmed requirements.
5. Do not report recommendations as violations.
6. Do not treat example module lists in the SRS
   as mandatory unless explicitly stated.
7. Equivalent function names are acceptable
   when their responsibilities clearly implement
   the confirmed requirement.
8. Check the actual implementation flow,
   not only exact function-name matches.
9. Check the complete technical design.
10. Do not assume missing information is a violation
    when it can be reported as an open question.
11. Identify genuine contradictions between sections.
12. Do not rewrite the design document.

FAIL CONDITIONS:

Return FAIL only when there is:
- A missing confirmed functional requirement.
- An implementation flow that cannot satisfy a requirement.
- A serious technical contradiction.
- An unsupported mandatory feature.
- An important inconsistency affecting implementation.

PASS CONDITIONS:

Return PASS when:
- All confirmed requirements have implementation flows.
- The architecture is consistent.
- No serious design violations exist.

OUTPUT FORMAT:

1. Overall Status: PASS / FAIL
2. Confirmed Requirement Coverage
3. Actual Design Violations
4. Consistency Issues
5. Open Questions
6. Final Recommendation

For requirement coverage, list each requirement ID
and its implementation module/function.

Keep the report concise and below 350 words.
"""

    user_prompt = f"""
ORIGINAL PROJECT IDEA:

{project_idea}

APPROVED SOFTWARE REQUIREMENTS SPECIFICATION:

{srs_document}

COMPLETE TECHNICAL DESIGN DOCUMENT:

{design_document}

Validate the complete design against the approved SRS.

Do not assume a requirement is missing merely because
the design uses an equivalent function name.

Distinguish actual violations from optional improvements
and unresolved questions.
"""

    return generate_response(
        system_prompt,
        user_prompt,
        max_tokens=1500
    )
