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
