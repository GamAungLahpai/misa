# MISA — Retrieval-Augmented Generation

[Documentation Index](README.md)

## Overview

MISA combines deterministic academic data retrieval with semantic retrieval to provide evidence for LLM-generated academic guidance.

SQLite supplies structured facts and numerical statistics. ChromaDB supplies textual documents and associated embeddings.

## Architecture

```mermaid
flowchart LR
    Q[Student Question] --> A[Specialist Agent]

    A --> M[MCP Tools]
    M --> F[Flask API]
    F --> DB[(SQLite)]

    M --> R[Retrieval Layer]
    R --> V[(ChromaDB)]

    DB --> E[Structured Evidence]
    V --> T[Textual Evidence]

    E --> L[LLM Reasoning]
    T --> L
    L --> O[Academic Guidance]
```

## Module Structure

```text
ai_service/rag/
├── chroma_client.py
├── chunker.py
└── retriever.py

ingestion/
├── import_course_knowledge.py
└── import_feedback_vectors.py
```

## Vector Store Configuration

| Property | Configuration |
|---|---|
| Database | ChromaDB |
| Storage | `storage/chroma/` |
| Embedding model | `all-MiniLM-L6-v2` |
| Embedding dimensions | 384 |
| Embedding execution | Local |
| Storage mode | Persistent |

### Collections

| Collection | Content | Indexed Documents |
|---|---|---:|
| `course_knowledge` | Academic descriptions and learning objectives | 0 |
| `student_feedback` | Synthetic feedback comments | 540 |

These counts represent the original local prototype dataset.

The academic collection remains empty pending source authorization.

The separate public demonstration dataset contains 180 synthetic feedback records. Its ingestion compatibility requires verification.

## Academic Document Preparation

```mermaid
flowchart LR
    A[Academic Documents] --> P[Course Parsing]
    P --> S[Section Detection]
    S --> C[Token Chunking]
    C --> M[Metadata]
    M --> R[Prepared Chunks]
    R -. Approved sources only .-> E[Embeddings]
    E -.-> V[(ChromaDB)]
```

The academic importer identifies course headings and recognized academic sections before splitting documents.

| Chunking Parameter | Value |
|---|---|
| Strategy | Section-aware token chunking |
| Tokenizer | Hugging Face tokenizer |
| Text window | 220 tokens |
| Overlap | 35 tokens |

Each chunk retains its course name, section heading, course and implementation codes, source metadata, and indexing eligibility.

A local preparation run produced 209 chunks from 17 course records.

The current importer prepares chunks locally but does not automatically index them. Dashed connections represent the subsequent authorized indexing stage.

## Feedback Indexing

```mermaid
flowchart LR
    J[Synthetic Feedback JSON] --> D[Document Preparation]
    D --> M[Metadata Attachment]
    M --> E[Local Embeddings]
    E --> V[(student_feedback)]
```

Each synthetic feedback comment is stored as an individual document.

Documents are indexed using upsert operations in batches of 100.

Metadata includes course and implementation codes, overall rating, difficulty, workload, teaching rating, content rating, and the synthetic data indicator.

## Retrieval Interfaces

| Function | Responsibility |
|---|---|
| `retrieve_documents()` | Shared semantic retrieval |
| `retrieve_course_knowledge()` | Retrieve eligible academic documents |
| `retrieve_feedback()` | Semantic retrieval of synthetic feedback |
| `retrieve_all_feedback()` | Retrieve all synthetic feedback for a course |

## Retrieval Strategies

### Semantic Retrieval

```mermaid
flowchart LR
    Q[Query] --> E[Query Embedding]
    E --> S[Similarity Search]
    M[Metadata Filters] --> S
    V[(ChromaDB)] --> S
    S --> T[Top-K Documents]
```

Semantic retrieval uses `collection.query()` and supports course filtering, source eligibility filtering, synthetic-data filtering, optional minimum difficulty, and configurable top-k retrieval.

Results contain document IDs, text, metadata, and vector distances.

Vector distances indicate relative similarity, not confidence probabilities.

### Full-Course Retrieval

```mermaid
flowchart LR
    C[Course Code] --> F[Metadata Filtering]
    V[(ChromaDB)] --> F
    F --> R[All Matching Feedback]
```

Full retrieval uses `collection.get()` without query embeddings or similarity ranking.

The Feedback Agent retrieves all matching synthetic feedback alongside SQL-based summary statistics. This strategy is suitable for the small prototype dataset.

| Strategy | Semantic Retrieval | Full Retrieval |
|---|---|---|
| Query embedding | Required | Not required |
| Similarity ranking | Yes | No |
| Returned documents | Top-k | All matching |
| Intended use | Topic-specific retrieval | Broad qualitative analysis |

Semantic feedback retrieval is exposed through MCP, although the dedicated Feedback Agent currently uses full-course retrieval.

## Design Decisions and Limitations

- Local embeddings avoid external embedding API dependencies.
- Section-aware chunking preserves academic context.
- Metadata filters constrain retrieval to relevant records.
- Full-course retrieval improves coverage for small datasets but requires additional limits as data grows.
- Semantic ranking relevance varies across queries.
- Academic-year filtering and advanced reranking are not implemented.
- Academic knowledge indexing remains pending authorization.

## Data Authorization

Academic documents require appropriate source authorization before indexing or external inference.

Synthetic feedback must not be represented as genuine student experiences or institutional statistics.

Metadata filters supplement source authorization but do not replace it.

Private source documents and generated vector databases remain outside public version control.

## Related Documentation

- [Database Design](erd.md)
- [MCP Implementation](mcp_implementation.md)
- [LLM Implementation](llm_implementation.md)
- [Setup Guide](setup_guide.md)
- [Demonstration Dataset](../demo_data/README.md)