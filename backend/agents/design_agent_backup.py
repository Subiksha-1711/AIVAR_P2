
from services.llm_service import generate_response


def create_design(project_idea, srs_document):

    context = f"""
ORIGINAL PROJECT IDEA:
{project_idea}

APPROVED SOFTWARE REQUIREMENTS SPECIFICATION:
{srs_document}
"""

    sections = [
        (
            "1. System Architecture and Module Design",
            """
            Explain the architecture and its layers.

            Identify the minimum Python modules required
            to implement the confirmed requirements.

            Follow the Main Modules section of the SRS
            whenever it specifies the project modules.

            Explain each module's responsibility and
            how the modules communicate.

            Establish one consistent architecture
            that all later sections must follow.
            """
        ),
        (
            "2. Data Flow",
            """
            Explain the step-by-step data flow for
            every confirmed functional operation.

            Identify how input moves through the application,
            how processing occurs and how results are returned.

            Use the modules established in Section 1.

            Use actual operations from the SRS.
            Do not describe unrelated workflows.
            """
        ),
        (
            "3. Database and Data Design",
            """
            Identify the data entities, attributes,
            relationships and identifiers required
            by the confirmed requirements.

            Explain primary keys and foreign keys
            wherever applicable.

            Use the storage technology specified
            in the project idea or approved SRS.

            Do not invent fields, constraints or entities.

            Do not add automatic timestamps such as
            created_at or updated_at unless requested.

            Keep the database design consistent
            with the architecture established earlier.
            """
        ),
        (
            "4. Project Structure and Function Design",
            """
            Propose a suitable Python project folder structure.

            Use the exact application modules established
            in Section 1 and the approved SRS.

            Identify the Python files, functions and classes
            needed for the actual project requirements.

            Map every confirmed functional requirement
            to the appropriate module and function.

            Do not introduce additional application modules
            without justification from the SRS.

            Keep all names and responsibilities consistent
            with the earlier sections.
            """
        ),
        (
            "5. Security, Error Handling and Open Questions",
            """
            Explain relevant technical design decisions for:

            - Configuration management
            - Data validation
            - Storage and database access, if applicable
            - Error handling
            - Security, where relevant
            - Transaction handling, where applicable

            Distinguish confirmed requirements
            from proposed technical decisions.

            List unresolved decisions under Open Questions.
            Keep optional improvements under Recommendations.

            Do not introduce new mandatory modules,
            fields or features in this section.
            """
        )
    ]

    complete_design = "# Technical Design Document\n"

    for title, instructions in sections:

        section_context = f"""
{context}

PREVIOUSLY GENERATED DESIGN SECTIONS:
{complete_design}

Generate the next section consistently with
the architecture and decisions already established.
"""

        system_prompt = f"""
You are a professional Software Design Agent
working inside a general-purpose Agentic Software Factory.

Generate only the following section:
{title}

SECTION INSTRUCTIONS:
{instructions}

STRICT RULES:

1. The original project idea and approved SRS
   are the sources of confirmed requirements.

2. The SRS is the source of truth for functionality
   and explicitly specified modules.

3. Design the system specifically for the
   project described in those documents.

4. Support any project domain.
   Never assume the project is a Library Management System.

5. Use Python for all application source code.

6. Select architecture, modules, functions,
   classes and data structures based on the actual project.

7. Do not use fixed table names, function names,
   module names or business rules from another project.

8. Do not introduce unrequested features.

9. Do not invent fields, business rules,
   database constraints or validation requirements.

10. Use the database technology specified
    in the project idea or approved SRS.

11. If database technology is unspecified,
    identify a suitable proposed option and
    clearly label it as a proposed design decision.

12. Do not assume every project requires a database.

13. Keep naming and architecture consistent
    with all previously generated sections.

14. Do not add new modules that contradict
    the approved SRS or the established architecture.

15. Separate confirmed requirements,
    proposed design decisions, open questions
    and recommendations.

16. Do not generate application source code.

17. Generate only the requested section.

18. Do not contradict the project idea or SRS.

19. If a requirement is ambiguous,
    identify it as an Open Question.

20. Do not silently convert recommendations
    into confirmed requirements.

21. Before returning the section, verify that
    it matches the SRS and all previous sections.
"""

        section_content = generate_response(
            system_prompt,
            section_context,
            max_tokens=1500
        )

        complete_design += f"\n\n## {title}\n\n{section_content}"

    return complete_design
