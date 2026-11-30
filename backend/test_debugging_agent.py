
from agents.debugging_agent import debug_code


source_code = """
def divide(a, b):
    return a / b

result = divide(10, 0)
print(result)
"""

error_report = """
Traceback (most recent call last):
  File "bug_test.py", line 5, in <module>
    result = divide(10, 0)
  File "bug_test.py", line 2, in divide
    return a / b
ZeroDivisionError: division by zero
"""


print("\nAnalyzing Python Error...\n")

result = debug_code(
    source_code,
    error_report
)

print("\n========== DEBUGGING REPORT ==========\n")

print(result)
