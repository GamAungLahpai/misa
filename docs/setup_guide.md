# MISA — Setup Guide

[Documentation Index](README.md) | [Main README](../README.md)

This guide describes the first-time installation and initialization
of the MISA development environment.

## 1. Prerequisites

- Python 3.12
- Node.js (supported LTS version recommended)
- npm
- Git
- Groq API key
- macOS, Linux, or Windows with WSL

SQLite is included with Python. ChromaDB is installed through the
Python dependencies.

Both databases operate locally without requiring separate
database servers.

The setup has been tested on macOS using the original development
dataset. Linux and WSL compatibility require verification.

## 2. Python Environment

Clone the repository and navigate to the project root.

Create and activate a Python virtual environment:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
```

Install the Python dependencies:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Verify dependency consistency:

```bash
python -m pip check
```

Python dependencies are defined in `requirements.txt`.

## 3. Frontend Dependencies

Install the frontend dependencies from the existing package
configuration:

```bash
cd frontend
npm ci
cd ..
```

Frontend dependencies are managed through:

- `frontend/package.json`
- `frontend/package-lock.json`

There is no need to initialize a new React application or install
the frontend packages individually.

## 4. Environment Configuration

Create the local environment configuration:

```bash
cp -n .env.example .env
```

Configure the environment variables:

```dotenv
GROQ_API_KEY=your_api_key

GROQ_GATEWAY_MODEL=openai/gpt-oss-20b
GROQ_REASONING_MODEL=openai/gpt-oss-120b

FLASK_BASE_URL=http://127.0.0.1:5000
AI_SERVICE_URL=http://127.0.0.1:8000
MCP_SERVER_URL=http://127.0.0.1:8001/mcp
```

A Groq API key can be obtained from:

https://console.groq.com/keys

Never commit `.env` or expose API credentials in frontend code.

## 5. Data Preparation

Private academic materials and generated databases are not
distributed through the public repository.

### Demonstration Dataset

The fictional dataset represents Northbridge Institute of Technology.

```text
demo_data/
├── README.md
├── cleaned.md
└── synthetic_feedback.json
```

It contains one fictional curriculum, six courses, academic
descriptions, prerequisite information, and 180 simulated
feedback records.

See [Demo Dataset](../demo_data/README.md) for more information.

### Preparing Input Files

The existing ingestion scripts expect source files in `data/`.

Use a fresh repository checkout without existing private data
or populated databases.

```bash
mkdir -p data
cp -n demo_data/cleaned.md data/
cp -n demo_data/synthetic_feedback.json data/
```

Do not mix demonstration data with private academic datasets
or overwrite an existing database.

### Compatibility Requirements

The fictional dataset follows the documented academic data
and feedback structures.

However, compatibility with the current ingestion scripts
has not been verified.

Before executing the imports, review the following:

- Academic document parsing format.
- Curriculum and course identifiers.
- Course implementation identifiers.
- Feedback JSON structure.
- Prerequisite relationship mappings.

Any hardcoded institutional identifiers must be adapted to
the selected dataset.

The following database initialization and ingestion commands
describe the workflow for compatible datasets.

## 6. SQLite Initialization

SQLite stores structured academic information, curriculum
relationships, numerical feedback, and conversation history.

Database location:

```text
storage/sqlite/misa.db
```

Initialize the database schema:

```bash
mkdir -p storage/sqlite
python -m backend.database.db
```

The relational schema is defined in:

```text
backend/database/schema.sql
```

### Import Academic Data

```bash
python -m ingestion.import_academic_data
```

### Import Synthetic Feedback

```bash
python -m ingestion.import_feedback
```

### Import Course Relationships

Ensure the relationship mappings correspond to the imported
course identifiers before executing:

```bash
python -m ingestion.import_relationships
```

Academic data must be imported before feedback and relationships
so that foreign key references can be resolved.

### Verify SQLite

```bash
python - <<'PY'
import sqlite3

with sqlite3.connect("storage/sqlite/misa.db") as connection:
    for table in (
        "curriculums",
        "courses",
        "course_implementations",
        "course_relationships",
        "course_feedback"
    ):
        count = connection.execute(
            f"SELECT COUNT(*) FROM {table}"
        ).fetchone()[0]

        print(f"{table}: {count}")

    violations = connection.execute(
        "PRAGMA foreign_key_check"
    ).fetchall()

    print("Foreign key violations:", violations)
PY
```

For the fictional dataset, successful ingestion should produce:

| Data | Expected Count |
|---|---:|
| Curricula | 1 |
| Courses | 6 |
| Course implementations | 6 |
| Synthetic feedback records | 180 |

The database must have no foreign key violations.

SQLite requires no separate startup command. Database connections
are managed by the Flask backend.

## 7. ChromaDB Initialization

ChromaDB stores textual documents, embeddings, and associated
metadata for semantic retrieval.

Storage location:

```text
storage/chroma/
```

Create the storage directory:

```bash
mkdir -p storage/chroma
```

Initialize the persistent collections:

```bash
python - <<'PY'
from ai_service.rag.chroma_client import (
    get_course_collection,
    get_feedback_collection
)

print("Course knowledge:", get_course_collection().count())
print("Student feedback:", get_feedback_collection().count())
PY
```

### Collections

| Collection | Purpose |
|---|---|
| `course_knowledge` | Academic textual knowledge |
| `student_feedback` | Qualitative student feedback |

### Index Synthetic Feedback

After verifying the feedback dataset format:

```bash
python -m ingestion.import_feedback_vectors
```

ChromaDB generates document embeddings locally using
all-MiniLM-L6-v2.

An internet connection may be required for the initial
embedding model download.

### Prepare Academic Knowledge

```bash
python -m ingestion.import_course_knowledge
```

The academic document preparation pipeline performs:

- Course metadata extraction.
- Academic section detection.
- Token-based chunking.
- Metadata attachment.

The current pipeline prepares academic chunks locally without
automatically indexing them.

Only synthetic or appropriately authorized academic documents
may be indexed and used for AI generation.

### Verify ChromaDB

```bash
python - <<'PY'
from ai_service.rag.chroma_client import (
    get_course_collection,
    get_feedback_collection
)

print("Course knowledge:", get_course_collection().count())
print("Student feedback:", get_feedback_collection().count())
PY
```

Successful ingestion of the fictional feedback dataset is
expected to produce 180 feedback documents.

The academic knowledge collection may remain empty because
academic document indexing is not automatic.

ChromaDB runs in persistent embedded mode. A separate
ChromaDB HTTP server is not required.

## 8. Launcher Permissions

Grant execution permissions to the service management scripts:

```bash
chmod +x scripts/start_services.sh scripts/stop_services.sh
```

These scripts manage the local backend services.

## 9. Data and Secret Management

The following must remain outside public version control:

- `.env` and API credentials.
- Private datasets in `data/`.
- Generated databases in `storage/`.
- Conversation histories.
- Runtime files and logs.
- Virtual environments.
- Frontend dependencies and generated build output.

The fictional dataset in `demo_data/` is intended for public
distribution.

## 10. Run the Application

Once the dependencies, environment configuration, and databases
are successfully prepared, continue to the [Running Guide](running_guide.md).

The Running Guide covers application startup, functional
verification, monitoring, shutdown, and troubleshooting.