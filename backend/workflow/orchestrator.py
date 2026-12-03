
import re
import subprocess
import sys
from pathlib import Path, PureWindowsPath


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
from tools.code_manager import (
    save_generated_files,
    apply_debugged_files
)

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

def run_debugging_loop(
    tests_passed,
    test_report,
    max_attempts=2
):

    repair_history = []

    for attempt in range(1, max_attempts + 1):

        if tests_passed:
            return True, test_report, repair_history

        print(
            f"\nDebugging attempt {attempt}/{max_attempts}"
        )

        # STEP 1: Collect application source and test files.

        source_code = collect_source_code(
            include_tests=True
        )

        # STEP 2: Ask the Debugging Agent for corrections.

        debugging_report = debug_code(
            source_code,
            test_report
        )

        save_document(
            f"debugging_report_attempt_{attempt}.md",
            debugging_report
        )

        print("\n========== DEBUGGING REPORT ==========\n")
        print(debugging_report)

        # STEP 3: Validate and apply corrections.

        applied_files, backup_dir = apply_debugged_files(
            debugging_report
        )

        if not applied_files:

            print(
                "\nNo corrections were applied. "
                "Stopping the debugging process."
            )

            return False, test_report, repair_history

        repair_history.append({
            "attempt": attempt,
            "files": applied_files,
            "backup": str(backup_dir)
        })

        # STEP 4: Run tests again.

        print("\nRunning unit tests after correction...\n")

        tests_passed, test_report = run_unit_tests()

        if tests_passed:

            print(
                "\nSUCCESS: All unit tests passed "
                "after automatic correction."
            )

            return True, test_report, repair_history

        print(
            "\nSome tests are still failing."
        )

    print(
        "\nMaximum debugging attempts reached."
    )

    return False, test_report, repair_history


def save_test_files(test_code):

    pattern = (
        r"FILE:\s*([a-zA-Z0-9_./\\-]+\.py)"
        r"\s*```python\s*(.*?)```"
    )

    matches = re.findall(
        pattern,
        test_code,
        re.DOTALL
    )

    if not matches:
        raise ValueError(
            "Testing Agent did not generate valid Python test files."
        )

    validated_tests = []
    seen_filenames = set()

    # Validate every generated test before saving any file.

    for filename, content in matches:

        normalized_name = filename.replace("\\", "/")
        relative_path = Path(normalized_name)
        windows_path = PureWindowsPath(filename)

        if (
            relative_path.is_absolute()
            or windows_path.is_absolute()
            or windows_path.drive
            or ".." in relative_path.parts
        ):
            raise ValueError(
                f"Invalid test file path: {filename}"
            )

        if not relative_path.name.startswith("test_"):
            raise ValueError(
                f"Test filename must start with test_: {filename}"
            )

        if not content.strip():
            raise ValueError(
                f"Empty test file: {filename}"
            )

        if normalized_name.lower() in seen_filenames:
            raise ValueError(
                f"Duplicate test file: {filename}"
            )

        compile(content, normalized_name, "exec")

        seen_filenames.add(normalized_name.lower())

        validated_tests.append(
            (relative_path, content)
        )

    # Save tests only after every file has passed validation.

    saved_test_files = []

    for relative_path, content in validated_tests:

        test_path = PROJECT_DIR / relative_path

        test_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        # unittest discovery enters nested folders only when
        # they are Python packages.
        parent = test_path.parent

        while parent != PROJECT_DIR and PROJECT_DIR in parent.parents:
            init_file = parent / "__init__.py"

            if not init_file.exists():
                init_file.write_text("", encoding="utf-8")

            parent = parent.parent

        test_path.write_text(
            content.strip() + "\n",
            encoding="utf-8"
        )

        saved_name = relative_path.as_posix()
        saved_test_files.append(saved_name)

        print(f"Saved test: {saved_name}")

    print(
        f"\nTotal test files generated: {len(saved_test_files)}"
    )

    return saved_test_files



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

    test_files = save_test_files(test_code)

    print("\nGenerated test files:", test_files)

    tests_passed, test_report = run_unit_tests()

   
    # STEP 6: Automatic Debugging and Retesting

    if not tests_passed:

        print("\n[6/7] Starting Automatic Debugging...\n")

        tests_passed, test_report, repair_history = (
            run_debugging_loop(
                tests_passed,
                test_report,
                max_attempts=2
            )
        )

        if not tests_passed:

            print(
                "\nWorkflow stopped because tests "
                "could not be passed after debugging."
            )

            return {
                "success": False,
                "stage": "testing",
                "test_report": test_report,
                "repair_history": repair_history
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
    source_code,
    test_report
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
        print("\nStarting Automatic Debugging...\n")

        tests_passed, test_report, repair_history = (
        run_debugging_loop(
            tests_passed,
            test_report,
            max_attempts=2
        )
    )

    if not tests_passed:

        return {
            "success": False,
            "stage": "testing",
            "test_report": test_report,
            "repair_history": repair_history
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
    source_code,
    test_report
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

    test_files = save_test_files(test_code)

    print("\nGenerated test files:", test_files)

    tests_passed, test_report = run_unit_tests()

    
    # STEP 3: Automatic Debugging and Retesting

    if not tests_passed:

        print("\n[3/4] Starting Automatic Debugging...\n")

        tests_passed, test_report, repair_history = (
            run_debugging_loop(
                tests_passed,
                test_report,
                max_attempts=2
            )
        )

        if not tests_passed:

            return {
                "success": False,
                "stage": "testing",
                "test_report": test_report,
                "repair_history": repair_history
            }



    # STEP 4: Documentation

    print("\n[4/4] Running Documentation Agent...\n")

    source_code = collect_source_code(
        include_tests=True
    )

    documentation = generate_documentation(
    project_idea,
    srs_document,
    design_document,
    source_code,
    test_report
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
        "test_files": test_files
    }
