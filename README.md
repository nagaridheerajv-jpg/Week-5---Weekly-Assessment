# Enterprise Document RAG System

## Project Overview

This project implements an Enterprise Retrieval-Augmented Generation (RAG) system that allows users to retrieve accurate information from multiple company documents and structured databases.

The system supports document ingestion, text extraction, chunking, metadata management, hybrid search, cross-encoder reranking, role-based access control (RBAC), SQL tools, and RAG evaluation using RAGAS.

## Key Features

### 1. Multi-Format Document Ingestion
- Supports PDF, DOCX, and Excel files.
- Extracts text from different document formats.
- Supports OCR fallback for scanned PDFs.
- Splits documents into manageable chunks.

### 2. Document Hashing and Incremental Indexing
- Uses SHA-256 hashing to identify document changes.
- Skips unchanged documents.
- Re-indexes only modified documents.
- Maintains an index registry with document metadata.

### 3. Asynchronous Ingestion
- Uses Celery for background document processing.
- Uses Redis as the message broker.
- Provides FastAPI endpoints to trigger and monitor ingestion tasks.

### 4. Hybrid Search
- BM25 keyword-based search.
- Vector similarity search.
- Reciprocal Rank Fusion (RRF) to combine search results.

### 5. Cross-Encoder Reranking
- Uses `cross-encoder/ms-marco-MiniLM-L-6-v2`.
- Retrieves top candidate chunks.
- Re-ranks results based on relevance.
- Returns the most relevant chunks.

### 6. Role-Based Access Control (RBAC)
- Supports Employee, HR, and Admin roles.
- Restricts access to HR-only documents.
- Filters unauthorized chunks before retrieval.

### 7. SQL Tools
- Retrieves employee leave balances.
- Counts employees by department.
- Uses parameterized SQL queries.
- Supports read-only database access.

### 8. RAGAS Evaluation
Evaluates RAG performance using:
- Faithfulness
- Answer Relevancy
- Context Precision
- Context Recall

Compares two configurations:
- Hybrid Search without Reranker
- Hybrid Search with Cross-Encoder Reranker

### 9. Failure Analysis
- Identifies low-scoring questions.
- Classifies retrieval and generation failures.
- Improves prompts and retrieval quality.

## Technology Stack

