
"""Small executable checks for the chunking helpers."""

try:
    from .chunking import split_text, create_chunks
except ImportError:  # Also support running this file directly from loaders/.
    from chunking import split_text, create_chunks

def main() -> None:
    # Test 1: split_text()
    text = """
Python is a programming language.
It is used for Artificial Intelligence.
It is also used for Machine Learning.
Python is easy to learn.
"""

    chunks = split_text(text, chunk_size=60, overlap=10)

    print("TEST 1: Split Text")
    for i, chunk in enumerate(chunks, start=1):
        print(f"\nChunk {i}:")
        print(chunk)


    # Test 2: create_chunks()
    documents = [
        {
            "text": "Python is useful for AI and ML applications.",
            "source": "python_notes.pdf",
            "page_or_section": "Page 1",
        },
        {
            "text": "FastAPI is used to build APIs using Python.",
            "source": "fastapi_notes.pdf",
            "page_or_section": "Page 2",
        },
    ]

    result = create_chunks(documents, chunk_size=30, overlap=5)

    print("\n\nTEST 2: Create Chunks")

    for chunk in result:
        print(chunk)


    # Test 3: Validate chunk metadata
    print("\n\nTEST 3: Metadata Validation")

    for chunk in result:
        assert {"text", "source", "page_or_section"} <= chunk.keys()

    print("All metadata fields are present!")


if __name__ == "__main__":
    main()
