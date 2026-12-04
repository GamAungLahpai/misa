# MISA — Entity Relationship Diagram

## 1. Overview

MISA uses SQLite as its relational application database, managed by the Flask backend. The database organizes curriculum information, course implementations, synthetic student feedback and anonymous conversations.

## 2. Entity Relationship Diagram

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

## 3. Entity Responsibilities

### Academic Structure

- **CURRICULUM:** Represents a degree programme's curriculum and specialization.
- **CURRICULUM_SECTION:** Organizes courses into academic categories, such as orientation, professional and elective studies.
- **COURSE:** Stores core course information, including course code, name and ECTS credits.
- **CURRICULUM_COURSE:** Connects courses to curriculum sections, allowing a course to appear in multiple curricula without duplicating its record.
- **COURSE_IMPLEMENTATION:** Represents a specific offering of a course, allowing academic years, assessment information and feedback to be distinguished.
- **COURSE_RELATIONSHIP:** Represents relationships between courses, including prerequisites and recommended parallel courses.

### Student Feedback

- **COURSE_FEEDBACK:** Stores individual synthetic feedback records associated with a specific course implementation. Numerical statistics are calculated using SQL, while sanitized comments are indexed in ChromaDB for qualitative analysis.

### Conversation Management

- **CHAT_SESSION:** Maintains anonymous conversation context, optionally associated with a selected course.
- **CHAT_MESSAGE:** Stores messages belonging to an anonymous chat session.

The MVP does not require user accounts or authentication.

## 4. Relationship with RAG

ChromaDB is maintained separately within the FastAPI AI service and is not part of the relational ERD. It stores authorized course knowledge and sanitized feedback text with embeddings and shared course and implementation identifiers.

SQLite supports structured queries and statistical analysis, while ChromaDB supports semantic retrieval. The AI service accesses SQLite through controlled Flask APIs or MCP tools.

## 5. Detailed ERD — Fields and Keys

The following physical-level ERD expands the logical diagram above with the fields, SQLite data types, primary keys and foreign keys defined in the proposed `backend/database/schema.sql`. Entity names correspond to the SQL table names.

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

### Key notation

- **PK (Primary Key):** Uniquely identifies a record.
- **FK (Foreign Key):** References a record in another table.
- **UK (Unique Key):** Prevents duplicate non-null values in the column.
- **Nullable:** The field may be unknown or unspecified.
- **Cardinality:** `||` means exactly one, `o|` means zero or one, and `o{` means zero or many.

### Additional database constraints

| Table | Constraint |
|---|---|
| `courses` | Credits must be greater than zero. |
| `curriculum_courses` | Each section and course pair must be unique. |
| `course_relationships` | Each source, target and relationship type combination must be unique; a course cannot reference itself. |
| `course_feedback` | Ratings must be between 1 and 5; workload must be non-negative; `is_synthetic` is 0 or 1 and defaults to 1. |
| `chat_sessions` | A course association is optional; timestamps default to the current timestamp on insertion. |
| `chat_messages` | Role must be `user` or `assistant`; deleting a session cascades to its messages. |

The detailed diagram documents the SQL schema previously defined for the MVP. It does not introduce new tables or columns. Detailed academic knowledge remains in the separate RAG knowledge store; SQLite retains structured data and synthetic feedback records.

