
def split_text(text, chunk_size=300, overlap=50):

    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError(
            "overlap must be >= 0 and smaller than chunk_size"
        )

    chunks = []

    start = 0

    while start < len(text):

        end = min(start + chunk_size, len(text))

        # Avoid cutting words when possible
        if end < len(text):

            space_position = text.rfind(
                " ",
                start,
                end
            )

            if space_position > start:
                end = space_position

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end == len(text):
            break

        start = max(end - overlap, start + 1)

    return chunks


def create_chunks(documents, chunk_size=300, overlap=50):

    all_chunks = []

    for document in documents:

        text_chunks = split_text(
            document["text"],
            chunk_size,
            overlap
        )

        for chunk in text_chunks:

            all_chunks.append({
                "text": chunk,
                "source": document["source"],
                "page_or_section": document["page_or_section"]
            })

    return all_chunks
