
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

            Identify the Python modules required to implement
            the confirmed functional requirements.

            Explain each module's responsibility and
            how the modules communicate.

            Derive module names and responsibilities
            from the actual project requirements.
            """
        ),
        (
            "2. Data Flow",
            """
            Explain the step-by-step data flow for
            every confirmed functional operation.

            Identify how input moves through the application,
            how processing occurs and how results are returned.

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

            If the project does not require a database,
            explain the appropriate data storage approach.

            Do not invent fields or constraints.
            Label unspecified design decisions as proposed.
            """
        ),
        (
            "4. Project Structure and Function Design",
            """
            Propose a suitable Python project folder structure.

            Identify the Python files, functions and classes
            needed for the actual project requirements.

            Explain the responsibility of each component.

            Use meaningful names derived from the project domain.

            Do not use fixed function signatures
            from another project.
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
            """
        )
    ]

    complete_design = "# Technical Design Document\n"

    for title, instructions in sections:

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

2. Design the system specifically for the
   project described in those documents.

3. Support any project domain.
   Never assume the project is a Library Management System.

4. Use Python for all application source code.

5. Select architecture, modules, functions,
   classes and data structures based on the actual project.

6. Do not use fixed table names, function names,
   module names or business rules from another project.

7. Do not introduce unrequested features.

8. Do not invent fields, business rules,
   database constraints or validation requirements.

9. Use the database technology specified
   in the project idea or approved SRS.

10. If database technology is unspecified,
    identify a suitable proposed option and
    clearly label it as a proposed design decision.

11. Do not assume every project requires a database.
    Choose an appropriate storage approach
    based on the actual requirements.

12. Keep naming consistent throughout the design.

13. Separate confirmed requirements,
    proposed design decisions, open questions
    and recommendations.

14. Do not generate application source code.

15. Generate only the requested section.

16. Do not contradict the project idea or SRS.

17. If a requirement is ambiguous,
    identify it as an Open Question.

18. Do not silently convert recommendations
    into confirmed requirements.

19. Keep the design clear, practical and
    suitable for implementation by Python developers.

20. Before returning the section, verify that
    its content matches the supplied project documents.
"""

        section_content = generate_response(
            system_prompt,
            context,
            max_tokens=1500
        )

        complete_design += f"\n\n## {title}\n\n{section_content}"

    return complete_design
