
from pathlib import Path


OUTPUT_DIR = Path(__file__).resolve().parent.parent / "outputs"


def save_document(filename, content):

    if not filename.endswith(".md"):
        raise ValueError("Only Markdown documents are allowed")

    if Path(filename).name != filename:
        raise ValueError("Invalid filename")

    if not isinstance(content, str):
        raise TypeError("Document content must be a string")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    file_path = OUTPUT_DIR / filename

    file_path.write_text(content, encoding="utf-8")

    print(f"Document saved successfully: {file_path}")

    return str(file_path)
