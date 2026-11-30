
from tools.code_manager import save_generated_files


sample_output = """
FILE: hello.py

```python
print("Hello from the generated project!")
```

FILE: calculator.py

```python
def add(a, b):
    return a + b
```
"""


saved_files = save_generated_files(sample_output)

print("\nFiles created successfully:")
for filename in saved_files:
    print("-", filename)
