
# MISA — ChromaDB and RAG Implementation

## 1. Overview

MISA uses Retrieval-Augmented Generation (RAG) to support academic guidance by combining structured academic information with textual knowledge retrieval.

The system separates structured data management from semantic retrieval:

- SQLite stores academic metadata, curriculum information and numerical feedback.
- ChromaDB stores textual documents, embeddings and associated metadata.
- FastAPI manages retrieval and AI processing.
- Flask provides controlled access to structured academic data.

---

## 2. System Architecture

```mermaid
flowchart TD
    A[FastAPI AI Service] --> B[Academic and Feedback Tools]
    A --> C[RAG Retrieval]

    B --> D[Flask REST API]
    D --> E[(SQLite)]

    C --> F[(ChromaDB)]

    B -.-> G[Prompt Augmentation]
    C -.-> G

    G -.-> H[Groq LLM]
    H -.-> I[Grounded Response]
```

Solid connections represent implemented data-access components. Dashed connections represent the planned LLM generation pipeline.

The AI service accesses structured information through Flask APIs rather than directly querying SQLite.

---

## 3. Project Structure

```text
misa/
├── ai_service/
│   ├── config.py
│   ├── rag/
│   │   ├── chroma_client.py
│   │   ├── chunker.py
│   │   └── retriever.py
│   └── tools/
│       ├── flask_client.py
│       ├── academic_tools.py
│       └── feedback_tools.py
├── ingestion/
│   ├── import_course_knowledge.py
│   └── import_feedback_vectors.py
├── data/
│   ├── cleaned.md
│   └── synthetic_feedback.json
└── storage/
    ├── sqlite/
    │   └── misa.db
    └── chroma/
```

---

## 4. ChromaDB Configuration

ChromaDB is configured as a persistent local vector database.

Storage location: `storage/chroma/`

Collection management is centralized in:

`ai_service/rag/chroma_client.py`

### Collections

| Collection | Responsibility | Documents |
|---|---|---:|
| course_knowledge | Academic descriptions, learning objectives and assessment information | 0 |
| student_feedback | Synthetic student feedback | 540 |

The academic collection remains empty pending source authorization.

### Embedding Configuration

| Property | Configuration |
|---|---|
| Embedding model | all-MiniLM-L6-v2 |
| Vector dimensions | 384 |
| Execution | Local |
| Embedding function | ChromaDB default |
| Storage | Persistent |
| External embedding API | Not required |

ChromaDB automatically generates document embeddings during insertion and query embeddings during semantic retrieval.

---

## 5. Document Preparation and Chunking

### 5.1 Academic Knowledge Pipeline

Academic documents are processed from `data/cleaned.md`.

The dataset covers 18 course records from the Information Technology degree programme, Machine Learning specialization (TXL24S1).

```mermaid
flowchart TD
    A[Academic Documents] --> B[Course Parsing]
    B --> C[Metadata Extraction]
    C --> D[Section Detection]
    D --> E[Token-Based Chunking]
    E --> F[Metadata Attachment]
    F --> G[Prepared Documents]
    G -.-> H[Source Authorization]
    H -.-> I[Embedding and Indexing]
    I -.-> J[(ChromaDB)]
```

The importer identifies Markdown headings, weekly schedules and recognized academic sections before splitting long text.

### 5.2 Chunking Configuration

File: `ai_service/rag/chunker.py`

| Property | Value |
|---|---|
| Strategy | Section-aware token chunking |
| Tokenizer | Hugging Face tokenizer |
| Maximum text-window size | 220 tokens |
| Chunk overlap | 35 tokens |

Each chunk includes its course name and section heading to preserve context during retrieval.

```mermaid
flowchart LR
    A[Academic Section] --> B[Tokenization]
    B --> C[Chunk 1]
    B --> D[Chunk 2]
    B --> E[Chunk 3]
```

Overlapping token windows preserve information across chunk boundaries.

### 5.3 Academic Metadata

Each academic chunk contains:

- `course_name`
- `course_code`
- `implementation_code`
- `section`
- `section_index`
- `chunk_index`
- `source`
- `data_status`
- `is_synthetic`
- `approved_for_indexing`

A total of 209 chunks have been prepared locally from 17 course records. Restricted material has been excluded.

Academic documents are not yet indexed in ChromaDB.

---

## 6. Synthetic Feedback Ingestion

File: `ingestion/import_feedback_vectors.py`

The feedback dataset contains 540 synthetic records across 18 course implementations, with 30 comments per implementation.

Each feedback comment is stored as an individual document without additional chunking.

```mermaid
flowchart LR
    A[Synthetic Feedback JSON] --> B[Document Preparation]
    B --> C[Metadata Attachment]
    C --> D[Embedding Model]
    D --> E[(student_feedback)]
```

Documents are inserted using ChromaDB upsert operations in batches of 100.

### Feedback Metadata

| Field | Description |
|---|---|
| course_code | Course identifier |
| implementation_code | Course implementation identifier |
| document_type | Document classification |
| overall_rating | Overall rating |
| difficulty_rating | Course difficulty |
| workload_hours_per_week | Weekly workload |
| teaching_rating | Teaching quality |
| content_rating | Course content quality |
| is_synthetic | Synthetic data indicator |

All feedback currently used by MISA is synthetic and does not represent actual student submissions.

---

## 7. Retrieval Implementation

File: `ai_service/rag/retriever.py`

### Retrieval Functions

| Function | Responsibility |
|---|---|
| retrieve_documents() | Shared semantic retrieval logic |
| retrieve_course_knowledge() | Retrieve approved academic documents |
| retrieve_feedback() | Semantic retrieval of synthetic feedback |
| retrieve_all_feedback() | Retrieve all synthetic feedback for a course |

### 7.1 Semantic Retrieval

Semantic retrieval uses ChromaDB's `collection.query()` method.

```mermaid
flowchart TD
    A[User Query] --> B[Query Embedding]
    B --> C[Vector Similarity Search]
    D[Metadata Filters] --> C
    E[(ChromaDB)] --> C
    C --> F[Top-K Documents]
```

Retrieval supports:

- Course-specific metadata filtering.
- Academic source eligibility filtering.
- Synthetic feedback filtering.
- Optional minimum difficulty filtering.
- Configurable top-k retrieval.

Each result contains the document ID, text, metadata and vector distance.

Smaller distances indicate closer vector matches, not confidence probabilities.

### 7.2 Full-Course Feedback Retrieval

Full retrieval uses ChromaDB's `collection.get()` method to retrieve all synthetic comments associated with a course.

```mermaid
flowchart LR
    A[Course Code] --> B[Metadata Filtering]
    C[(ChromaDB)] --> B
    B --> D[All Matching Feedback]
```

This method does not require query embeddings or similarity ranking.

It is suitable for broad qualitative analysis because the current dataset contains only 30 comments per course implementation.

### 7.3 Retrieval Method Comparison

| Property | Semantic Retrieval | Full Retrieval |
|---|---|---|
| ChromaDB method | query() | get() |
| Query embedding | Required | Not required |
| Metadata filtering | Supported | Supported |
| Similarity ranking | Yes | No |
| Returned documents | Top-k | All matching |
| Primary use | Topic-specific questions | Broad feedback analysis |

---

## 8. Retrieval Strategy

MISA selects the appropriate data source according to the information required.

| Information Required | Retrieval Strategy |
|---|---|
| Course metadata and credits | Flask academic tools |
| Curriculum and prerequisites | Flask academic tools |
| Numerical feedback statistics | Flask feedback tools |
| Broad qualitative feedback | Full-course feedback retrieval |
| Topic-specific feedback | Semantic retrieval |
| Detailed academic knowledge | Academic semantic retrieval, pending authorized indexing |
| Complex academic guidance | Combined structured and textual information |

Numerical statistics are calculated using SQLite rather than an LLM.

Full retrieval complements semantic search and is primarily a solution for the current small dataset. Automatic routing between these strategies is planned for the AI Gateway.

---

## 9. Planned RAG Generation

The generation layer will combine retrieved information with the student's question to produce grounded responses.

```mermaid
flowchart TD
    A[Student Question] --> B[Retrieval Strategy]

    B --> C[Structured Academic Tools]
    B --> D[ChromaDB Retrieval]

    C --> E[Verified Statistics and Facts]
    D --> F[Retrieved Documents]

    E --> G[Prompt Augmentation]
    F --> G
    A --> G

    G --> H[Groq LLM]
    H --> I[Grounded Response]
```

The LLM will synthesize available information, acknowledge missing evidence and clearly distinguish synthetic feedback from actual student experiences.

Prompt augmentation and LLM generation are not yet implemented.

---

## 10. Data Privacy and Authorization

- Unapproved academic documents must not be indexed or transmitted to external LLM providers.
- Restricted academic materials are excluded from knowledge ingestion.
- Synthetic feedback must be clearly identified in generated responses.
- Private academic materials and environment secrets must remain excluded from public version control.
- Production use of institutional feedback requires appropriate authorization and privacy safeguards.

Metadata filtering provides an additional retrieval safeguard but does not replace source authorization.

---

## 11. Design Decisions

| Decision | Rationale |
|---|---|
| Separate SQLite and ChromaDB | Separate structured queries from semantic retrieval |
| Local embeddings | Avoid external embedding API dependencies |
| Persistent vector storage | Reuse indexed documents |
| Section-aware chunking | Preserve academic context |
| Metadata filtering | Maintain course-specific retrieval |
| Individual feedback documents | Preserve complete feedback comments |
| Full-course retrieval | Improve evidence coverage for broad questions |
| SQL-based statistics | Ensure deterministic numerical results |

### Current Limitations

- Academic knowledge indexing remains pending authorization.
- Semantic ranking relevance is inconsistent for some queries.
- Synthetic feedback has limited diversity.
- Full-course retrieval requires additional limits as the dataset grows.
- Retrieval currently operates at course level without academic-year filtering.

Future improvements may include hybrid search, reranking, improved embedding models and more diverse datasets.

---

## 12. Implementation Status

| Component | Status |
|---|---|
| ChromaDB configuration | Implemented |
| Academic document parsing | Implemented |
| Token-based chunking | Implemented |
| Academic chunk preparation | Implemented |
| Synthetic feedback embeddings | Implemented |
| Semantic retrieval | Implemented |
| Metadata filtering | Implemented |
| Full-course feedback retrieval | Implemented |
| Academic knowledge indexing | Pending authorization |
| Groq LLM integration | Pending |
| Prompt augmentation | Pending |
| End-to-end RAG generation | Pending |
