# Enterprise RAG – Experiment Log

## Experiment 1: Hybrid Search Without Reranker

**Experiment ID:** EXP-01

**Configuration:** Baseline – Without Reranker

**What changed:**
- Used BM25 + Vector hybrid search.
- Disabled Cross-Encoder reranker.
- Retrieved top 20 candidates using hybrid retrieval.
- Selected final top 5 chunks using RRF ranking.

**Model Configuration:**
- Embedding Model: all-MiniLM-L6-v2
- Retrieval: BM25 + FAISS Vector Search
- RRF Constant: 60
- Final Top K: 5

**Evaluation Dataset:** golden_dataset.jsonl (15 questions)

**RAGAS Metrics:**

| Metric | Score |
|---|---|
| Faithfulness | [Enter actual score] |
| Answer Relevancy | [Enter actual score] |
| Context Precision | [Enter actual score] |
| Context Recall | [Enter actual score] |

**Observation:**

This configuration uses hybrid retrieval without a cross-encoder reranker. It serves as the baseline for comparison.

**Decision:**

Baseline configuration. Compare its performance with EXP-02 before selecting the recommended configuration.

---

## Experiment 2: Hybrid Search With Reranker

**Experiment ID:** EXP-02

**Configuration:** Hybrid Search + Cross-Encoder Reranker

**What changed:**
- Kept BM25 + Vector hybrid retrieval.
- Retrieved top 20 candidate chunks.
- Enabled Cross-Encoder reranking.
- Selected the final top 5 chunks based on reranker relevance scores.

**Model Configuration:**
- Embedding Model: all-MiniLM-L6-v2
- Reranker: cross-encoder/ms-marco-MiniLM-L-6-v2
- Retrieval: BM25 + FAISS Vector Search
- RRF Constant: 60
- Final Top K: 5

**Evaluation Dataset:** golden_dataset.jsonl (15 questions)

**RAGAS Metrics:**

| Metric | Score |
|---|---|
| Faithfulness | [Enter actual score] |
| Answer Relevancy | [Enter actual score] |
| Context Precision | [Enter actual score] |
| Context Recall | [Enter actual score] |

**Observation:**

The cross-encoder reranks the retrieved candidates based on query-document relevance. This adds an extra processing step and may increase retrieval latency.

**Decision:**

Compare all four RAGAS metrics and latency against EXP-01. Select this configuration only if the measured improvement justifies the additional processing cost.

---

## Final Experiment Comparison

| Metric | EXP-01: Without Reranker | EXP-02: With Reranker |
|---|---|---|
| Faithfulness | [Score] | [Score] |
| Answer Relevancy | [Score] | [Score] |
| Context Precision | [Score] | [Score] |
| Context Recall | [Score] | [Score] |
| Average Score | [Score] | [Score] |

## Final Decision

**Recommended Configuration:** [Enter selected configuration after comparing actual results]

**Reason:**

The recommended configuration is selected based on the actual RAGAS scores, especially faithfulness, context precision and context recall. Latency and computational overhead are also considered.

**Learning:**

1. Hybrid search combines keyword-based and semantic retrieval.
2. Cross-encoder reranking improves the ordering of retrieved candidates when relevant.
3. RAGAS helps evaluate answer quality and retrieval quality separately.
4. Evaluation results should be used to select the best configuration rather than assuming reranking always improves performance.

**Experiment Status:** Completed after actual scores and final decision are recorded.