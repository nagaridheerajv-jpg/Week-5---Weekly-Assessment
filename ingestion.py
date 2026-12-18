
import os
import json

from pathlib import Path
from datetime import datetime, timezone

from .document_loader import load_document
from .hashing import file_hash
from .chunking import create_chunks
from .access_control import HR_ONLY_FILES, allowed_roles_for_source


BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "data"
REGISTRY_FILE = DATA_DIR / "index_registry.json"
CHUNKS_FILE = DATA_DIR / "indexed_chunks.jsonl"

DATA_DIR.mkdir(exist_ok=True)


# Load previous registry
def load_registry():
    if REGISTRY_FILE.exists():
        with open(REGISTRY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)

    return {}


# Save registry
def save_registry(registry):
    temp_file = REGISTRY_FILE.with_suffix(".tmp")

    with open(temp_file, "w", encoding="utf-8") as f:
        json.dump(registry, f, indent=4)

    os.replace(temp_file, REGISTRY_FILE)


# Load previously indexed chunks
def load_existing_chunks():
    if not CHUNKS_FILE.exists():
        return []

    chunks = []

    with open(CHUNKS_FILE, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                chunks.append(json.loads(line))

    return chunks


# Save all chunks
def save_chunks(chunks):
    temp_file = CHUNKS_FILE.with_suffix(".tmp")

    with open(temp_file, "w", encoding="utf-8") as f:
        for chunk in chunks:
            f.write(
                json.dumps(chunk, ensure_ascii=False) + "\n"
            )

    os.replace(temp_file, CHUNKS_FILE)


# Main ingestion function
def ingest_documents(paths):

    registry = load_registry()
    existing_chunks = load_existing_chunks()

    indexed_count = 0
    skipped_count = 0

    indexed_files = []
    skipped_files = []

    for path in paths:

        path = Path(path).resolve()
        source = path.relative_to(BASE_DIR).as_posix()

        print(f"\nChecking: {source}")

        # Generate new hash
        current_hash = file_hash(path)

        # Check previous hash
        old_record = registry.get(source)

        if old_record and old_record["hash"] == current_hash:

            print("UNCHANGED - Skipping:", source)

            skipped_count += 1
            skipped_files.append(source)

            continue

        print("CHANGED / NEW FILE - Re-indexing:", source)

        # Extract document text
        documents = load_document(str(path))

        # Convert into chunks
        chunks = create_chunks(documents)

        # Preserve original creation date on updates
        if old_record:
            created_date = old_record["created_date"]
        else:
            created_date = datetime.fromtimestamp(
                path.stat().st_ctime,
                tz=timezone.utc
            ).isoformat()

        # Current sync time
        last_synced_at = datetime.now(
            timezone.utc
        ).isoformat()

        # Assign metadata and access roles to every chunk
        filename = path.name.lower()

        for chunk in chunks:

            chunk["source"] = source
            chunk["created_date"] = created_date
            chunk["last_synced_at"] = last_synced_at

            chunk["allowed_roles"] = allowed_roles_for_source(filename)

        # Remove old chunks belonging to this source
        existing_chunks = [
            chunk for chunk in existing_chunks
            if chunk["source"] != source
        ]

        # Add updated chunks
        existing_chunks.extend(chunks)

        # Update registry
        registry[source] = {
            "hash": current_hash,
            "file_name": path.name,
            "created_date": created_date,
            "last_synced_at": last_synced_at,
            "chunks_count": len(chunks)
        }

        indexed_count += 1
        indexed_files.append(source)

        print("Indexed chunks:", len(chunks))

    # Save updated files after processing all documents
    save_registry(registry)
    save_chunks(existing_chunks)

    return {
        "indexed_count": indexed_count,
        "skipped_count": skipped_count,
        "indexed_files": indexed_files,
        "skipped_files": skipped_files,
        "total_chunks": len(existing_chunks)
    }
