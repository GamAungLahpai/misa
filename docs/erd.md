# MISA — Database Design

[Documentation Index](README.md)

## Overview

SQLite stores MISA's structured academic information, synthetic feedback, and anonymous conversation state.

The database is owned by the Flask backend. AI components retrieve structured data through REST APIs and MCP tools.
## Entity Relationship Diagram

```mermaid
erDiagram
    CURRICULUM ||--o{ CURRICULUM_SECTION : contains
    CURRICULUM_SECTION ||--o{ CURRICULUM_COURSE : includes
    COURSE ||--o{ CURRICULUM_COURSE : mapped_to
    COURSE ||--o{ COURSE_IMPLEMENTATION : has
    COURSE_IMPLEMENTATION ||--o{ COURSE_FEEDBACK : receives
    COURSE ||--o{ COURSE_RELATIONSHIP : source
    COURSE ||--o{ COURSE_RELATIONSHIP : target
    COURSE o|--o{ CHAT_SESSION : context
    CHAT_SESSION ||--o{ CHAT_MESSAGE : contains
```
--- 
## Detailed Entity Relationship Diagram

```mermaid
erDiagram
    curriculums ||--o{ curriculum_sections : contains
    curriculum_sections ||--o{ curriculum_courses : includes
    courses ||--o{ curriculum_courses : mapped_to
    courses ||--o{ course_implementations : has
    course_implementations ||--o{ course_feedback : receives
    courses ||--o{ course_relationships : source
    courses ||--o{ course_relationships : target
    courses o|--o{ chat_sessions : context
    chat_sessions ||--o{ chat_messages : contains

    curriculums {
        INTEGER id PK
        TEXT curriculum_code UK
        TEXT programme_name
        TEXT specialization "nullable"
        INTEGER total_credits
        INTEGER curriculum_year "nullable"
    }

    curriculum_sections {
        INTEGER id PK
        INTEGER curriculum_id FK
        TEXT name
        INTEGER required_credits
    }

    courses {
        INTEGER id PK
        TEXT course_code UK "nullable"
        TEXT name
        REAL credits
    }

    curriculum_courses {
        INTEGER id PK
        INTEGER section_id FK
        INTEGER course_id FK
    }

    course_implementations {
        INTEGER id PK
        INTEGER course_id FK
        TEXT implementation_code UK
        TEXT academic_year "nullable"
        TEXT study_period "nullable"
    }

    course_relationships {
        INTEGER id PK
        INTEGER source_course_id FK
        INTEGER target_course_id FK
        TEXT relationship_type
    }

    course_feedback {
        INTEGER id PK
        INTEGER implementation_id FK
        INTEGER overall_rating
        INTEGER difficulty_rating
        REAL workload_hours_per_week
        INTEGER teaching_rating
        INTEGER content_rating
        TEXT comment
        INTEGER is_synthetic
    }

    chat_sessions {
        TEXT id PK
        INTEGER course_id FK "nullable"
        TEXT academic_year "nullable"
        INTEGER study_year "nullable"
        TEXT created_at
        TEXT updated_at
    }

    chat_messages {
        INTEGER id PK
        TEXT session_id FK
        TEXT role
        TEXT content
        TEXT created_at
    }
```

## Entity Responsibilities

| Entity | Responsibility |
|---|---|
| `curriculums` | Degree programme and specialization metadata |
| `curriculum_sections` | Academic categories and credit requirements |
| `courses` | Shared course identity and credits |
| `curriculum_courses` | Association between courses and curriculum sections |
| `course_implementations` | Individual course offerings |
| `course_relationships` | Prerequisites and other course dependencies |
| `course_feedback` | Synthetic ratings, workload, and comments |
| `chat_sessions` | Persistent anonymous conversation context |
| `chat_messages` | Ordered conversation history |

## Database Constraints

| Table | Constraint |
|---|---|
| `courses` | Credits must be positive |
| `curriculum_courses` | Unique section and course pair |
| `course_relationships` | Unique source, target, and relationship type; no self-reference |
| `course_feedback` | Ratings between 1 and 5; non-negative workload; synthetic flag |
| `chat_sessions` | Optional active course; UUID identifier |
| `chat_messages` | User or assistant role; cascading deletion with session |

Foreign key enforcement is enabled for SQLite connections.

Course codes identify academic courses. Implementation codes identify individual offerings of those courses.

Nullable academic fields preserve missing information without introducing invented values.

## Relationship with Vector Storage

ChromaDB is maintained separately from the relational database.

Shared course and implementation codes connect structured academic records with textual documents and embeddings.

The relational database remains responsible for structured facts and numerical statistics. ChromaDB provides semantic retrieval.

## Schema Location

- [`backend/database/schema.sql`](../backend/database/schema.sql)
- [`backend/database/db.py`](../backend/database/db.py)

## Related Documentation

- [Backend Implementation](backend_implementation.md)
- [RAG Implementation](rag_implementation.md)
- [Chat API and Memory](chat_memory_implementation.md)
- [Frontend Implementation](frontend_implementation.md)
- [Setup Guide](setup_guide.md)