import re

from services.llm_service import generate_response


def prepare_design_for_validation(design_document):

    section_matches = list(
        re.finditer(
            r"(?m)^##\s+\d+\.\s+.*$",
            design_document
        )
    )

    selected_sections = []

    for index, match in enumerate(section_matches):

        start = match.start()
        end = (
            section_matches[index + 1].start()
            if index + 1 < len(section_matches)
            else len(design_document)
        )

        section = design_document[start:end]
        heading = match.group().lower()

        if "data flow" in heading:

            subsections = list(
                re.finditer(r"(?m)^###\s+.*$", section)
            )

            if not subsections:
                selected_sections.append(section[:5000])
                continue

            selected_sections.append(section[:500])

            for sub_index, sub_match in enumerate(subsections):

                sub_start = sub_match.start()
                sub_end = (
                    subsections[sub_index + 1].start()
                    if sub_index + 1 < len(subsections)
                    else len(section)
                )

                selected_sections.append(
                    section[sub_start:sub_end][:700]
                )

        else:
            selected_sections.append(section[:1800])

    return "\n\n".join(selected_sections)


def validate_design(project_idea, srs_document, design_document):

    compact_design = prepare_design_for_validation(
        design_document
    )

    system_prompt = """
You are a strict Software Design Validation Agent
inside a general-purpose Agentic Software Factory.

The original project idea and approved SRS are the
sources of truth.

Validate the technical design for:

1. Coverage of every confirmed functional requirement.
2. Unsupported features and business rules.
3. Data fields, structures and constraints.
4. Database or storage design, where applicable.
5. Function names, parameters and responsibilities.
6. Identifier consistency across modules.
7. Python project structure.
8. Security and error handling, where relevant.
9. Data flow between application components.
10. Missing or ambiguous design details.

STRICT RULES:

- Support any project domain.
- Never assume a particular project type.
- Do not invent requirements.
- Do not treat proposed decisions as confirmed requirements.
- Do not report open questions as actual violations.
- Do not require unspecified fields to be finalised.
- Do not assume every project needs a database.
- Do not accept unsupported features as mandatory.
- Check that every confirmed operation has an implementation flow.
- Do not rewrite the design document.

Return FAIL only for actual requirement violations,
missing confirmed requirements, serious technical
contradictions or important inconsistencies.

Return PASS when all confirmed requirements are covered
and no actual design violations exist.

OUTPUT FORMAT:

1. Overall Status: PASS / FAIL
2. Confirmed Requirement Coverage
3. Actual Design Violations
4. Consistency Issues
5. Open Questions
6. Final Recommendation

Keep the report below 350 words.
"""

    user_prompt = f"""
ORIGINAL PROJECT IDEA:

{project_idea}

APPROVED SRS:

{srs_document}

TECHNICAL DESIGN EXTRACTS:

{compact_design}

Validate the design against the complete SRS.

The technical design extracts contain selected portions
of each main design section. Identify any requirement
that cannot be verified from the available information
as an open question rather than assuming it is satisfied.

Do not confuse proposed decisions or open questions
with actual requirement violations.
"""

    return generate_response(
        system_prompt,
        user_prompt,
        max_tokens=1500
    )
