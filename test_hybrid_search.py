
from hybrid_search import bm25_search, hybrid_search, vector_search

query = "What is the work from home policy?"

print("\n========== BM25 SEARCH ==========")

bm25_results = bm25_search(query, k=5)

for i, result in enumerate(bm25_results, start=1):
    print(f"\nResult {i}")
    print("Text:", result["text"])
    print("Score:", result["score"])
    print("Source:", result["source"])


print("\n========== VECTOR SEARCH ==========")

vector_results = vector_search(query, k=5)

for i, result in enumerate(vector_results, start=1):
    print(f"\nResult {i}")
    print("Text:", result["text"])
    print("Score:", result["score"])
    print("Source:", result["source"])

results = hybrid_search(
    query,
    retrieve_k=20,
    final_k=5
)

print("\n========== CROSS-ENCODER RERANKING ==========")

for rank, result in enumerate(results, start=1):

    print(f"\nFinal Rank: {rank}")
    print("Text:", result["text"])
    print("Source:", result["source"])
    print("Page:", result["page_or_section"])
    print("RRF Score:", result["rrf_score"])
    print("Rerank Score:", result["rerank_score"])

print("\nTotal final results:", len(results))
