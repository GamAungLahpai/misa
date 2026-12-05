# MISA — Backend Implementation

[Documentation Index](README.md)

## Overview

The Flask backend manages structured academic information, numerical feedback analysis, and persistent conversations.

It provides the application-facing REST API and acts as the authoritative access layer for SQLite.

The React frontend communicates with Flask, while the independent FastAPI service accesses structured academic information through controlled APIs.

## Architecture

```mermaid
flowchart LR
    C[React Frontend] --> F[Flask Application]

    F --> R[Academic and Chat Routes]
    R --> S[Domain Services]
    S --> DB[(SQLite)]

    F --> CR[Conversation Route]
    CR --> CS[Conversation Service]
    CS --> S
    CS --> AI[FastAPI Client]
```

Flask Blueprints organize HTTP endpoints, while service modules contain application logic and database operations.

Database connections use parameterized SQL, foreign key enforcement, and dictionary-compatible rows.

## Module Structure

```text
backend/
├── app.py
├── database/
│   ├── db.py
│   └── schema.sql
├── routes/
│   ├── courses.py
│   ├── curriculum.py
│   ├── feedback.py
│   ├── chat.py
│   └── conversation.py
└── services/
    ├── course_service.py
    ├── curriculum_service.py
    ├── feedback_service.py
    ├── chat_service.py
    ├── conversation_service.py
    └── ai_client.py
```

## Service Responsibilities

| Service | Responsibility |
|---|---|
| `course_service.py` | Course search, metadata, implementations, relationships |
| `curriculum_service.py` | Curriculum metadata and nested course structure |
| `feedback_service.py` | SQL-based statistics and rating distributions |
| `chat_service.py` | Session, message, and context persistence |
| `conversation_service.py` | End-to-end conversation coordination |
| `ai_client.py` | HTTP communication with FastAPI |

## Data Ingestion

```mermaid
flowchart LR
    A[Academic Metadata] --> I[Academic Importer]
    B[Synthetic Feedback] --> F[Feedback Importer]
    C[Course Dependencies] --> R[Relationship Importer]

    I --> DB[(SQLite)]
    F --> DB
    R --> DB
```

The ingestion modules reside in `ingestion/`:

- `import_academic_data.py`
- `import_feedback.py`
- `import_relationships.py`

Academic records are imported before dependent feedback and course relationships.

The original prototype dataset contains 18 course implementations and 540 synthetic feedback records.

A separate fictional demonstration dataset is provided in `demo_data/`. Its compatibility with the current ingestion scripts requires verification.

SQLite is stored locally in `storage/sqlite/misa.db` and does not require a separate database server.

See the [Database Design](erd.md) and [Setup Guide](setup_guide.md) for schema details and initialization procedures.

## REST API Reference

Base URL: `http://127.0.0.1:5000`

The backend exposes 18 REST API endpoints.

### Academic APIs

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health` | Service health |
| GET | `/api/courses/` | List courses |
| GET | `/api/courses/search?q=...` | Search courses |
| GET | `/api/courses/<code>` | Course details |
| GET | `/api/courses/<code>/implementations` | Course offerings |
| GET | `/api/courses/<code>/relationships` | Course dependencies |
| GET | `/api/curriculums/` | List curricula |
| GET | `/api/curriculums/<code>` | Curriculum details |
| GET | `/api/curriculums/<code>/structure` | Sections and courses |

### Feedback APIs

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/feedback/<code>/summary` | Aggregated statistics |
| GET | `/api/feedback/<code>/distribution` | Rating distribution |

### Conversation APIs

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/chat/sessions` | Create session |
| GET | `/api/chat/sessions/<id>` | Retrieve session |
| DELETE | `/api/chat/sessions/<id>` | Delete session |
| POST | `/api/chat/sessions/<id>/messages` | Store message |
| GET | `/api/chat/sessions/<id>/messages` | Retrieve history |
| PATCH | `/api/chat/sessions/<id>/context` | Update context |
| POST | `/api/chat/sessions/<id>/chat` | Generate AI response |

The conversation request lifecycle and AI contracts are documented in [Chat API and Memory](chat_memory_implementation.md).

## Numerical Feedback Analysis

Feedback statistics are calculated using SQLite rather than an LLM.

The feedback summary includes:

- Total feedback count.
- Average overall, difficulty, teaching, and content ratings.
- Average weekly workload.
- Synthetic data indicator.

The service uses SQL `COUNT()`, `AVG()`, and grouped rating distributions.

Missing rating categories are represented by zero counts. All prototype feedback records are synthetic.

## Frontend Integration

The React frontend communicates with the Flask REST API through the Vite development proxy.

Flask manages conversation persistence and coordinates AI requests through FastAPI.

The frontend receives complete generated responses without accessing internal AI services or databases directly.

See [Frontend Implementation](frontend_implementation.md) for client-side architecture.

## Design Decisions

| Decision | Rationale |
|---|---|
| Flask Blueprints | Modular HTTP endpoints |
| Service layer | Separate routing from application logic |
| Parameterized SQL | Avoid unsafe SQL construction |
| SQL-based statistics | Deterministic numerical calculations |
| UUID sessions | Anonymous conversation management |
| Partial context updates | Preserve unrelated session information |
| Centralized database access | Maintain clear application and AI service boundaries |

## Limitations

- Course search uses substring matching.
- Some academic metadata may be unavailable.
- Feedback statistics aggregate across course implementations.
- Authentication and session access controls are not implemented.
- Public deployment requires rate limiting and retention policies.

Local verification covered academic retrieval, feedback distribution, session management, message persistence, and contextual chat integration.

Comprehensive automated testing and fictional dataset ingestion verification remain pending.

## Related Documentation

- [Database Design](erd.md)
- [Chat API and Memory](chat_memory_implementation.md)
- [MCP Implementation](mcp_implementation.md)
- [Frontend Implementation](frontend_implementation.md)
- [Setup Guide](setup_guide.md)
- [Running Guide](running_guide.md)