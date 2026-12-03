
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from workflow.orchestrator import (
    run_workflow,
    resume_workflow,
    PROJECT_DIR
)


# Application setup

app = FastAPI(
    title="Agentic Software Factory API",
    description="Multi-agent software development system",
    version="1.0.0"
)


# Frontend connection

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# Output directory

OUTPUT_DIR = Path(__file__).resolve().parent / "outputs"


# Request model

class ProjectRequest(BaseModel):
    project_idea: str


# 1. API health check

@app.get("/")
def home():

    return {
        "message": "Agentic Software Factory API is running"
    }


# 2. Run complete workflow

@app.post("/run")
def start_workflow(request: ProjectRequest):

    if not request.project_idea.strip():
        raise HTTPException(
            status_code=400,
            detail="Project idea cannot be empty."
        )

    try:
        result = run_workflow(request.project_idea)
        return result

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


# 3. Resume existing workflow

@app.post("/resume")
def resume_existing_workflow(request: ProjectRequest):

    if not request.project_idea.strip():
        raise HTTPException(
            status_code=400,
            detail="Project idea cannot be empty."
        )

    try:
        result = resume_workflow(request.project_idea)
        return result

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


# 4. List all generated Python files

@app.get("/files")
def list_generated_files():

    if not PROJECT_DIR.is_dir():
        return {"files": []}

    files = sorted(
        file.relative_to(PROJECT_DIR).as_posix()
        for file in PROJECT_DIR.rglob("*.py")
        if file.is_file()
        and "__pycache__" not in file.parts
    )

    return {
        "files": files
    }


# 5. Read a generated Python file

@app.get("/files/{filename:path}")
def read_generated_file(filename: str):

    relative_path = Path(filename)

    if (
        relative_path.is_absolute()
        or ".." in relative_path.parts
        or not filename.endswith(".py")
        or "__pycache__" in relative_path.parts
    ):
        raise HTTPException(
            status_code=400,
            detail="Invalid filename."
        )

    file_path = (PROJECT_DIR / relative_path).resolve()

    try:
        file_path.relative_to(PROJECT_DIR.resolve())
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Invalid file path."
        )

    if not file_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="File not found."
        )

    return {
        "filename": relative_path.as_posix(),
        "content": file_path.read_text(encoding="utf-8")
    }


# 6. List generated documents

@app.get("/documents")
def list_generated_documents():

    documents = sorted(
        file.name
        for file in OUTPUT_DIR.glob("*.md")
        if file.is_file()
    )

    return {
        "documents": documents
    }


# 7. Read a generated document

@app.get("/documents/{filename}")
def read_generated_document(filename: str):

    if (
        Path(filename).name != filename
        or not filename.endswith(".md")
    ):
        raise HTTPException(
            status_code=400,
            detail="Invalid document filename."
        )

    file_path = OUTPUT_DIR / filename

    if not file_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    return {
        "filename": filename,
        "content": file_path.read_text(encoding="utf-8")
    }
