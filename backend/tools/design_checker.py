
import re


def check_design(design_document):

    errors = []

    if not design_document or not design_document.strip():

        errors.append("Technical Design Document is empty.")

    required_sections = [
        "System Architecture and Module Design",
        "Data Flow",
        "Database and Data Design",
        "Project Structure and Function Design",
        "Security, Error Handling and Open Questions"
    ]

    for section in required_sections:

        if section.lower() not in design_document.lower():

            errors.append(
                f"Missing design section: {section}"
            )

    if not re.search(
        r"\bpython\b",
        design_document,
        re.IGNORECASE
    ):

        errors.append(
            "Python application development is not identified."
        )

    if errors:

        print("\nDESIGN CHECK: FAILED")

        for error in errors:
            print("-", error)

        return False

    print("\nDESIGN CHECK: PASSED")
    print("All generic design structure checks passed.")

    return True
