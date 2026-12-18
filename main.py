"""Load every supported document in a directory."""

from pathlib import Path
import sys

from loaders.document_loader import DocumentRecord, load_document

SUPPORTED_EXTENSIONS = frozenset({".pdf", ".docx", ".xlsx", ".xlsm"})


def main(documents_dir: str | Path | None = None) -> list[DocumentRecord]:
    """Load all supported documents and continue past individual failures.

    When no directory is supplied, use the project's ``Documents`` directory.
    """
    documents_dir = (
        Path(documents_dir)
        if documents_dir is not None
        else Path(__file__).resolve().parent / "Documents"
    )
    if not documents_dir.is_dir():
        print(f"Documents directory not found: {documents_dir}", file=sys.stderr)
        return []

    all_records: list[DocumentRecord] = []
    failures: list[tuple[str, Exception]] = []

    for path in sorted(documents_dir.iterdir(), key=lambda item: item.name.casefold()):
        if path.is_file() and path.suffix.casefold() in SUPPORTED_EXTENSIONS:
            try:
                records = load_document(path)
            except Exception as error:
                failures.append((path.name, error))
                print(f"Could not load {path.name}: {error}", file=sys.stderr)
                continue
            all_records.extend(records)
            print(f"Loaded {path.name}: {len(records)} text records")

    print(f"Loaded {len(all_records)} text records from {documents_dir}")
    if failures:
        print(f"Skipped {len(failures)} document(s) due to loading errors.", file=sys.stderr)
    return all_records


if __name__ == "__main__":
    main()



from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional

from loaders.tasks import process_ingestion
from celery.result import AsyncResult
from loaders.celery_app import celery


app = FastAPI(
    title="Enterprise Document Ingestion API"
)


BASE_DIR = Path(__file__).resolve().parent

DOCUMENTS_DIR = BASE_DIR / "Documents"


SUPPORTED_EXTENSIONS = {
    ".pdf",
    ".docx",
    ".xlsx",
    ".xlsm"
}


class IngestRequest(BaseModel):

    paths: Optional[list[str]] = None


@app.get("/")
def home():

    return {
        "message": "Enterprise Ingestion API is running"
    }


# POST /ingest
@app.post("/ingest")
def start_ingestion(request: IngestRequest):

    # If no paths are given, process all supported files
    if request.paths is None:

        paths = [
            str(path)
            for path in DOCUMENTS_DIR.iterdir()
            if path.is_file()
            and path.suffix.lower() in SUPPORTED_EXTENSIONS
        ]

    else:

        paths = []

        for file_path in request.paths:

            candidate = (BASE_DIR / file_path).resolve()

            # Prevent access outside documents folder
            try:
                candidate.relative_to(DOCUMENTS_DIR.resolve())
            except ValueError:
                raise HTTPException(
                    status_code=400,
                    detail="Files must be inside documents folder"
                )

            if not candidate.is_file():

                raise HTTPException(
                    status_code=404,
                    detail=f"File not found: {file_path}"
                )

            if candidate.suffix.lower() not in SUPPORTED_EXTENSIONS:

                raise HTTPException(
                    status_code=400,
                    detail="Unsupported file format"
                )

            paths.append(str(candidate))

    if not paths:

        raise HTTPException(
            status_code=400,
            detail="No supported documents found"
        )

    # Send task to background queue
    task = process_ingestion.apply_async(
        args=[paths]
    )

    # Return immediately
    return {

        "message": "Ingestion task added to queue",

        "task_id": task.id,

        "status": "queued"
    }


# GET /ingest/status/{task_id}
@app.get("/ingest/status/{task_id}")
def get_ingestion_status(task_id: str):

    task_result = AsyncResult(
        task_id,
        app=celery
    )

    response = {

        "task_id": task_id,

        "status": task_result.status
    }

    if task_result.state == "PROGRESS":

        response["progress"] = task_result.info

    elif task_result.successful():

        response["result"] = task_result.result

    elif task_result.failed():

        response["error"] = str(task_result.result)

    return response
