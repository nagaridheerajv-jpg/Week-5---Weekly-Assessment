
import json
from pathlib import Path

import numpy as np

from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer, CrossEncoder
from loaders.access_control import allowed_roles_for_source


# Load chunks from JSONL file
def load_chunks():
    chunks = []
    chunks_path = Path(__file__).resolve().parent / "loaders" / "data" / "indexed_chunks.jsonl"

    with chunks_path.open("r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                chunk = json.loads(line)
                chunk["allowed_roles"] = allowed_roles_for_source(chunk["source"])
                chunks.append(chunk)

    return chunks


# Load all document chunks
chunks = load_chunks()

# Extract text from chunks
documents = [chunk["text"] for chunk in chunks]


# -----------------------------
# 1. BM25 INDEX
# -----------------------------

# Tokenize documents
tokenized_documents = [
    document.lower().split()
    for document in documents
]

# Build BM25 index
bm25_index = BM25Okapi(tokenized_documents)


def _visible_indices(role):
    """Return indexes visible to the requested role; deny access for unknown roles."""
    if not isinstance(role, str):
        return np.array([], dtype=int)

    role_name = role.casefold()
    return np.array(
        [
            index
            for index, chunk in enumerate(chunks)
            if role_name in {allowed.casefold() for allowed in chunk["allowed_roles"]}
        ],
        dtype=int,
    )


# Load Cross-Encoder model
reranker = CrossEncoder(
    "cross-encoder/ms-marco-MiniLM-L-6-v2"
)


# -----------------------------
# 2. VECTOR INDEX
# -----------------------------

# Load embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")

# Convert documents into embeddings
embeddings = model.encode(
    documents,
    convert_to_numpy=True
)

# Normalize embeddings
embeddings = embeddings.astype("float32")
embedding_norms = np.linalg.norm(embeddings, axis=1, keepdims=True)
embeddings = embeddings / np.maximum(embedding_norms, 1e-12)


# -----------------------------
# 3. BM25 SEARCH
# -----------------------------

def bm25_search(query, k=5, role="Employee"):

    if k <= 0:
        return []

    visible_indices = _visible_indices(role)
    if visible_indices.size == 0:
        return []

    tokenized_query = query.lower().split()

    scores = bm25_index.get_scores(tokenized_query)

    visible_scores = scores[visible_indices]
    top_indices = visible_indices[
        np.argsort(visible_scores)[::-1][:min(k, visible_indices.size)]
    ]

    results = []

    for index in top_indices:
        results.append({
            "text": documents[index],
            "score": float(scores[index]),
            "source": chunks[index]["source"],
            "page_or_section": chunks[index]["page_or_section"],
            "allowed_roles": chunks[index]["allowed_roles"],
        })

    return results


# -----------------------------
# 4. VECTOR SEARCH
# -----------------------------

def vector_search(query, k=5, role="Employee"):

    if k <= 0:
        return []

    visible_indices = _visible_indices(role)
    if visible_indices.size == 0:
        return []

    query_embedding = model.encode(
        [query],
        convert_to_numpy=True
    ).astype("float32")

    query_norm = np.linalg.norm(query_embedding, axis=1, keepdims=True)
    query_embedding = query_embedding / np.maximum(query_norm, 1e-12)

    scores = embeddings @ query_embedding[0]
    visible_scores = scores[visible_indices]
    top_indices = visible_indices[
        np.argsort(visible_scores)[::-1][:min(k, visible_indices.size)]
    ]

    results = []

    for index in top_indices:
        results.append({
            "text": documents[index],
            "score": float(scores[index]),
            "source": chunks[index]["source"],
            "page_or_section": chunks[index]["page_or_section"],
            "allowed_roles": chunks[index]["allowed_roles"],
        })

    return results




def hybrid_search(query, retrieve_k=20, final_k=5, rrf_constant=60,role="Employee"):

    # Step 1: Retrieve top 20 from BM25
    bm25_results = bm25_search(query, k=retrieve_k, role=role)

    # Step 2: Retrieve top 20 from Vector Search
    vector_results = vector_search(query, k=retrieve_k, role=role)

    # Step 3: Apply Reciprocal Rank Fusion
    rrf_scores = {}

    for rank, result in enumerate(bm25_results, start=1):
        chunk_text = result["text"]

        if chunk_text not in rrf_scores:
            rrf_scores[chunk_text] = {
                "score": 0,
                "result": result
            }

        rrf_scores[chunk_text]["score"] += (
            1 / (rrf_constant + rank)
        )

    for rank, result in enumerate(vector_results, start=1):
        chunk_text = result["text"]

        if chunk_text not in rrf_scores:
            rrf_scores[chunk_text] = {
                "score": 0,
                "result": result
            }

        rrf_scores[chunk_text]["score"] += (
            1 / (rrf_constant + rank)
        )

    # Step 4: Sort by RRF score
    hybrid_results = sorted(
        rrf_scores.values(),
        key=lambda item: item["score"],
        reverse=True
    )

    # Step 5: Keep top 20 hybrid results
    top_20 = []

    for item in hybrid_results[:retrieve_k]:
        result = item["result"].copy()
        result["rrf_score"] = item["score"]
        top_20.append(result)

    # Step 6: Cross-Encoder reranking
    final_results = rerank_results(
        query,
        top_20,
        top_k=final_k
    )

    return final_results




def rerank_results(query, results, top_k=5):

    if not results:
        return []

    # Create question and document pairs
    pairs = [
        [query, result["text"]]
        for result in results
    ]

    # Calculate relevance scores
    scores = reranker.predict(pairs)

    # Attach scores to results
    for result, score in zip(results, scores):
        result["rerank_score"] = float(score)

    # Sort by Cross-Encoder score
    reranked_results = sorted(
        results,
        key=lambda item: item["rerank_score"],
        reverse=True
    )

    # Return top 5
    return reranked_results[:top_k]




def hybrid_rrf_search(query, retrieve_k=20, final_k=3, rrf_constant=60,role="Employee"):

    bm25_results = bm25_search(query, k=retrieve_k, role=role)
    vector_results = vector_search(query, k=retrieve_k, role=role)

    rrf_scores = {}

    # BM25 ranking scores
    for rank, result in enumerate(bm25_results, start=1):

        chunk_id = result["text"]

        if chunk_id not in rrf_scores:
            rrf_scores[chunk_id] = {
                "score": 0,
                "result": result
            }

        rrf_scores[chunk_id]["score"] += (
            1 / (rrf_constant + rank)
        )

    # Vector ranking scores
    for rank, result in enumerate(vector_results, start=1):

        chunk_id = result["text"]

        if chunk_id not in rrf_scores:
            rrf_scores[chunk_id] = {
                "score": 0,
                "result": result
            }

        rrf_scores[chunk_id]["score"] += (
            1 / (rrf_constant + rank)
        )

    # Sort by RRF score
    sorted_results = sorted(
        rrf_scores.values(),
        key=lambda item: item["score"],
        reverse=True
    )

    final_results = []

    for item in sorted_results[:final_k]:

        result = item["result"].copy()
        result["rrf_score"] = item["score"]

        final_results.append(result)

    return final_results
