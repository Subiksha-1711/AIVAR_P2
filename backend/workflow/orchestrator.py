
import re
import subprocess
import sys
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent

if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))


from agents.requirement_agent import analyze_requirements
from agents.design_agent import create_design
from agents.design_validation_agent import validate_design
from agents.coding_agent import generate_code
from agents.testing_agent import generate_tests
from agents.debugging_agent import debug_code
from agents.documentation_agent import generate_documentation

from tools.document_manager import save_document
from tools.design_checker import check_design
from tools.code_manager import save_generated_files


OUTPUT_DIR = BASE_DIR / "outputs"
PROJECT_DIR = OUTPUT_DIR / "generated_project"



def collect_source_code(include_tests=False):

    source_code = ""

    ignored_directories = {
        "__pycache__",
        ".venv",
        "venv",
        "site-packages"
    }

    for file_path in sorted(PROJECT_DIR.rglob("*.py")):

        if any(
            part in ignored_directories
            for part in file_path.parts
        ):
            continue

        if not include_tests and file_path.name.startswith("test_"):
            continue

        relative_path = file_path.relative_to(PROJECT_DIR).as_posix()

        source_code += f"\n\nFILE: {relative_path}\n\n"

        source_code += file_path.read_text(
            encoding="utf-8"
        )

    if not source_code.strip():
        raise FileNotFoundError(
            "No Python source files found in generated_project."
        )

    return source_code


def run_unit_tests():

    print("\n========== RUNNING UNIT TESTS ==========\n")

    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "unittest",
            "discover",
            "-s",
            str(PROJECT_DIR),
            "-p",
            "test_*.py",
            "-v"
        ],
        cwd=PROJECT_DIR,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace"
    )

    test_report = result.stdout + "\n" + result.stderr

    print(test_report)

    return result.returncode == 0, test_report


def run_workflow(project_idea):

    print("\n========================================")
    print("      AGENTIC SOFTWARE FACTORY")
    print("========================================")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    PROJECT_DIR.mkdir(parents=True, exist_ok=True)

    # STEP 1: Requirement Analysis

    print("\n[1/7] Running Requirement Analysis Agent...\n")

    srs_document = analyze_requirements(project_idea)

    save_document(
        "requirements.md",
        srs_document
    )

    # STEP 2: Design Generation

    print("\n[2/7] Running Design Agent...\n")

    design_document = create_design(
        project_idea,
        srs_document
    )

    is_design_valid = check_design(design_document)

    if not is_design_valid:

        print("\nWorkflow stopped: Local design check failed.")

        return {
            "success": False,
            "stage": "design_check"
        }

    save_document(
        "technical_design.md",
        design_document
    )

    # STEP 3: Design Validation

    print("\n[3/7] Running Design Validation Agent...\n")

    validation_report = validate_design(
        project_idea,
        srs_document,
        design_document
    )

    save_document(
        "validation_report.md",
        validation_report
    )

    validation_passed = re.search(
        r"OVERALL STATUS.{0,100}\bPASS\b",
        validation_report,
        re.IGNORECASE | re.DOTALL
    )

    if not validation_passed:

        print("\nWorkflow stopped: Design validation did not confirm PASS.")

        return {
            "success": False,
            "stage": "design_validation"
        }

    # STEP 4: Code Generation

    print("\n[4/7] Running Coding Agent...\n")

    generated_code = generate_code(
        project_idea,
        srs_document,
        design_document
    )

    saved_files = save_generated_files(generated_code)

    print("\nGenerated application files:", saved_files)

    # STEP 5: Test Generation and Execution

    print("\n[5/7] Running Testing Agent...\n")

    source_code = collect_source_code()

    test_code = generate_tests(
        project_idea,
        srs_document,
        design_document,
        source_code
    )

    save_document(
        "generated_tests.md",
        test_code
    )

    test_match = re.search(
        r"FILE:\s*(test_[a-zA-Z0-9_]+\.py)\s*```python\s*(.*?)```",
        test_code,
        re.DOTALL
    )

    if not test_match:
        raise ValueError(
            "Testing Agent did not generate a valid Python test file."
        )

    test_filename = test_match.group(1)
    test_content = test_match.group(2).strip()

    test_path = PROJECT_DIR / test_filename

    test_path.write_text(
        test_content + "\n",
        encoding="utf-8"
    )

    test_files = [test_filename]

    print("\nGenerated test files:", test_files)

    tests_passed, test_report = run_unit_tests()

    # STEP 6: Debugging, if tests fail

    if not tests_passed:

        print("\n[6/7] Running Debugging Agent...\n")

        source_code = collect_source_code(
            include_tests=True
        )

        debugging_report = debug_code(
            source_code,
            test_report
        )

        save_document(
            "debugging_report.md",
            debugging_report
        )

        print("\n========== DEBUGGING REPORT ==========\n")
        print(debugging_report)

        print("\nWorkflow stopped because some tests failed.")

        return {
            "success": False,
            "stage": "testing",
            "debugging_report": debugging_report
        }

    print("\nAll generated unit tests passed.")

    # STEP 7: Documentation

    print("\n[7/7] Running Documentation Agent...\n")

    source_code = collect_source_code(
        include_tests=True
    )

    documentation = generate_documentation(
        project_idea,
        srs_document,
        design_document,
        source_code
    )

    save_document(
        "project_documentation.md",
        documentation
    )

    print("\n========================================")
    print("       WORKFLOW COMPLETED")
    print("========================================")

    print("\nGenerated documents:")
    print("- requirements.md")
    print("- technical_design.md")
    print("- validation_report.md")
    print("- generated_tests.md")
    print("- project_documentation.md")

    print("\nGenerated application folder:")
    print(PROJECT_DIR)

    return {
        "success": True,
        "stage": "completed",
        "generated_files": saved_files,
        "test_files": test_files
    }

def resume_workflow(project_idea):

    print("\n========================================")
    print("      RESUMING AGENTIC SOFTWARE FACTORY")
    print("========================================")

    # Load existing documents

    requirements_path = OUTPUT_DIR / "requirements.md"
    design_path = OUTPUT_DIR / "technical_design.md"
    validation_path = OUTPUT_DIR / "validation_report.md"

    required_documents = [
        requirements_path,
        design_path,
        validation_path
    ]

    for document_path in required_documents:

        if not document_path.exists():
            raise FileNotFoundError(
                f"Required document not found: {document_path}"
            )

    srs_document = requirements_path.read_text(
        encoding="utf-8"
    )

    design_document = design_path.read_text(
        encoding="utf-8"
    )

    validation_report = validation_path.read_text(
        encoding="utf-8"
    )

    # Check existing design

    if not check_design(design_document):
        return {
            "success": False,
            "stage": "design_check"
        }

    validation_passed = re.search(
        r"OVERALL STATUS.{0,100}\bPASS\b",
        validation_report,
        re.IGNORECASE | re.DOTALL
    )

    if not validation_passed:
        return {
            "success": False,
            "stage": "design_validation"
        }

    # Check existing application

    source_code = collect_source_code()

    test_files = list(
    PROJECT_DIR.rglob("test_*.py")
)

    if not test_files:
        raise FileNotFoundError(
            "No generated unit test files found."
        )

    # Run existing unit tests

    print("\nRunning existing unit tests...\n")

    tests_passed, test_report = run_unit_tests()

    if not tests_passed:

        print("\nRunning Debugging Agent...\n")

        source_code = collect_source_code(
            include_tests=True
        )

        debugging_report = debug_code(
            source_code,
            test_report
        )

        save_document(
            "debugging_report.md",
            debugging_report
        )

        print("\n========== DEBUGGING REPORT ==========\n")
        print(debugging_report)

        return {
            "success": False,
            "stage": "testing",
            "debugging_report": debugging_report
        }

    print("\nAll unit tests passed.")

    # Generate documentation

    print("\nRunning Documentation Agent...\n")

    source_code = collect_source_code(
        include_tests=True
    )

    documentation = generate_documentation(
        project_idea,
        srs_document,
        design_document,
        source_code
    )

    save_document(
        "project_documentation.md",
        documentation
    )

    print("\n========================================")
    print("       WORKFLOW COMPLETED")
    print("========================================")

    print("\nGenerated documentation:")
    print("- project_documentation.md")

    return {
        "success": True,
        "stage": "completed",
        "test_files": [
            file.name for file in test_files
        ]
    }


def continue_after_validation(project_idea):

    print("\n========================================")
    print("   CONTINUING AFTER DESIGN VALIDATION")
    print("========================================")

    requirements_path = OUTPUT_DIR / "requirements.md"
    design_path = OUTPUT_DIR / "technical_design.md"
    validation_path = OUTPUT_DIR / "validation_report.md"

    for path in [
        requirements_path,
        design_path,
        validation_path
    ]:
        if not path.exists():
            raise FileNotFoundError(
                f"Required document not found: {path}"
            )

    srs_document = requirements_path.read_text(
        encoding="utf-8"
    )

    design_document = design_path.read_text(
        encoding="utf-8"
    )

    validation_report = validation_path.read_text(
        encoding="utf-8"
    )

    if not re.search(
        r"OVERALL STATUS.{0,100}\bPASS\b",
        validation_report,
        re.IGNORECASE | re.DOTALL
    ):
        print("\nWorkflow stopped: Design validation did not pass.")

        return {
            "success": False,
            "stage": "design_validation"
        }

    if not check_design(design_document):
        return {
            "success": False,
            "stage": "design_check"
        }

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    PROJECT_DIR.mkdir(parents=True, exist_ok=True)

    # STEP 1: Code Generation

    print("\n[1/4] Running Coding Agent...\n")

    generated_code = generate_code(
        project_idea,
        srs_document,
        design_document
    )

    saved_files = save_generated_files(generated_code)

    print("\nGenerated application files:", saved_files)

    # STEP 2: Test Generation and Execution

    print("\n[2/4] Running Testing Agent...\n")

    source_code = collect_source_code()

    test_code = generate_tests(
        project_idea,
        srs_document,
        design_document,
        source_code
    )

    save_document(
        "generated_tests.md",
        test_code
    )

    test_match = re.search(
        r"FILE:\s*(test_[a-zA-Z0-9_]+\.py)\s*```python\s*(.*?)```",
        test_code,
        re.DOTALL
    )

    if not test_match:
        raise ValueError(
            "Testing Agent did not generate a valid Python test file."
        )

    test_filename = test_match.group(1)
    test_content = test_match.group(2).strip()

    test_path = PROJECT_DIR / test_filename

    test_path.write_text(
        test_content + "\n",
        encoding="utf-8"
    )

    print("\nGenerated test file:", test_filename)

    tests_passed, test_report = run_unit_tests()

    # STEP 3: Debugging, if tests fail

    if not tests_passed:

        print("\n[3/4] Running Debugging Agent...\n")

        source_code = collect_source_code(
            include_tests=True
        )

        debugging_report = debug_code(
            source_code,
            test_report
        )

        save_document(
            "debugging_report.md",
            debugging_report
        )

        print("\n========== DEBUGGING REPORT ==========\n")
        print(debugging_report)

        return {
            "success": False,
            "stage": "testing",
            "debugging_report": debugging_report
        }

    print("\nAll generated unit tests passed.")

    # STEP 4: Documentation

    print("\n[4/4] Running Documentation Agent...\n")

    source_code = collect_source_code(
        include_tests=True
    )

    documentation = generate_documentation(
        project_idea,
        srs_document,
        design_document,
        source_code
    )

    save_document(
        "project_documentation.md",
        documentation
    )

    print("\n========================================")
    print("       WORKFLOW COMPLETED")
    print("========================================")

    return {
        "success": True,
        "stage": "completed",
        "generated_files": saved_files,
        "test_files": [test_filename]
    }
