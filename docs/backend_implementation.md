# MISA — Backend Implementation

## 1. Overview

MISA (Metropolia Intelligent Senior Assistant) is an academic guidance proof of concept. Its Flask backend manages structured academic information, synthetic student feedback and anonymous conversations in SQLite.

The future FastAPI AI service will retrieve this information through controlled APIs rather than directly querying the database.

The current backend supports:

- Course information and search
- Curriculum navigation
- Course implementations
- Course relationships and prerequisites
- Numerical feedback analysis
- Anonymous chat session management
- Conversation history
- Structured conversation context

The foundational Flask backend is complete for the local MVP, with 17 REST API endpoints. No LLM is required for these operations.

---

## 2. Backend Architecture

```mermaid
flowchart LR
    A[Postman / Future Clients] --> B[Flask REST API]
    B --> C[Service Layer]
    C --> D[Database Access]
    D <--> E[(SQLite)]
```

| Layer | Responsibility |
|---|---|
| `app.py` | Creates the Flask application and registers Blueprints. |
| `routes/` | Defines HTTP endpoints, validates inputs and returns JSON responses. |
| `services/` | Implements application logic, SQL queries, statistical calculations and session management. |
| `database/` | Manages SQLite connections and schema initialization. |
| `ingestion/` | Imports academic metadata, course relationships and synthetic feedback. |

Flask Blueprints separate API modules without requiring multiple Flask applications.

SQL parameters are bound using `?` placeholders rather than concatenating user input into SQL statements. Database connections use `sqlite3.Row` for conversion to dictionaries and enable foreign key enforcement.

### Backend Module Architecture

```mermaid
flowchart TD
    A[Flask Application]

    A --> B[Course Routes]
    A --> C[Curriculum Routes]
    A --> D[Feedback Routes]
    A --> E[Chat Routes]

    B --> F[Course Service]
    C --> G[Curriculum Service]
    D --> H[Feedback Service]
    E --> I[Chat Service]

    F --> J[Database Access]
    G --> J
    H --> J
    I --> J

    J <--> K[(SQLite)]
```

---

## 3. Implemented Project Structure

```text
misa/
├── backend/
│   ├── app.py
│   ├── database/
│   │   ├── db.py
│   │   └── schema.sql
│   ├── routes/
│   │   ├── courses.py
│   │   ├── curriculum.py
│   │   ├── feedback.py
│   │   └── chat.py
│   └── services/
│       ├── course_service.py
│       ├── curriculum_service.py
│       ├── feedback_service.py
│       └── chat_service.py
├── ingestion/
│   ├── import_academic_data.py
│   ├── import_feedback.py
│   └── import_relationships.py
├── data/
│   ├── raw_data.txt
│   ├── cleaned.md
│   └── synthetic_feedback.json
├── storage/
│   └── sqlite/
│       └── misa.db
├── docs/
│   ├── mvp_doc.md
│   ├── erd.md
│   ├── system_design.md
│   └── backend_implementation.md
├── .env
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

This tree shows the files relevant to the Flask backend milestone, not the entire repository.

Private academic materials, environment secrets and local database files must remain excluded from public version control.

---

## 4. Database and Data Ingestion

The MVP focuses on curriculum `TXL24S1` (Information Technology, Software Engineering: Machine Learning, 240 ECTS).

It includes detailed metadata for 18 course implementations and a designed dataset of 540 synthetic feedback records (30 per implementation).

### Database Tables

| Table | Purpose |
|---|---|
| `curriculums` | Degree programme metadata. |
| `curriculum_sections` | Study categories and required credits. |
| `courses` | Course codes, names and ECTS credits. |
| `curriculum_courses` | Links courses to curriculum sections. |
| `course_implementations` | Specific offerings of courses. |
| `course_relationships` | Prerequisites, parallel courses and other dependencies. |
| `course_feedback` | Synthetic ratings, workload and comments. |
| `chat_sessions` | Anonymous conversation context. |
| `chat_messages` | User messages and assistant responses. |

See [erd.md](erd.md) for the full entity relationships, fields and keys.

### Data Ingestion Pipeline

```mermaid
flowchart LR
    A[Cleaned Academic Data] --> D[Academic Importer]
    B[Synthetic Feedback JSON] --> E[Feedback Importer]
    C[Defined Course Relationships] --> F[Relationship Importer]

    D --> G[(SQLite)]
    E --> G
    F --> G
```

Academic data is imported before feedback and relationships so foreign key references can be resolved.

Course codes identify courses, while implementation codes identify specific offerings.

Example:

- Course code: `TX00EY33`
- Implementation code: `TX00EY33-3009`
- Course name: Neural Networks

---

## 5. Service Layer

The service layer separates application logic and database operations from HTTP request handling.

### 5.1 Course Service

File: `backend/services/course_service.py`

| Function | Responsibility |
|---|---|
| `get_all_courses()` | List course records. |
| `get_course_by_code(course_code)` | Retrieve one course by code. |
| `search_courses(query)` | Search names or codes using SQL `LIKE`. |
| `get_course_implementations(course_code)` | Retrieve offerings for a course. |
| `get_course_relationships(course_code)` | Retrieve relationships in both directions. |

Course search currently uses basic substring matching.

Course relationships are retrieved in both directions so the future AI service can identify prerequisites as well as courses that build upon the selected course.

### 5.2 Curriculum Service

File: `backend/services/curriculum_service.py`

| Function | Responsibility |
|---|---|
| `get_all_curriculums()` | List available curricula. |
| `get_curriculum_by_code(curriculum_code)` | Retrieve curriculum metadata. |
| `get_curriculum_structure(curriculum_code)` | Return curriculum, sections and nested course lists. |

The curriculum structure supports future academic planning and study guidance.

```mermaid
flowchart TD
    A[Curriculum] --> B[Curriculum Sections]
    B --> C[Curriculum Courses]
    C --> D[Courses]
```

### 5.3 Feedback Service

File: `backend/services/feedback_service.py`

| Function | Responsibility |
|---|---|
| `get_feedback_summary(course_code)` | Calculate feedback count and average ratings and workload. |
| `get_rating_distribution(course_code)` | Count overall ratings in each category from 1 to 5. |

Numerical calculations are performed using SQLite rather than an LLM.

### 5.4 Chat Service

File: `backend/services/chat_service.py`

| Function | Responsibility |
|---|---|
| `create_session()` | Create a new anonymous session using UUID4. |
| `get_session(session_id)` | Retrieve session information. |
| `delete_session(session_id)` | Delete a session and associated messages. |
| `add_message(session_id, role, content)` | Store a user or assistant message. |
| `get_messages(session_id)` | Retrieve conversation history ordered by message ID. |
| `update_session_context(session_id, context)` | Partially update structured conversation context. |

The backend currently contains 16 service functions across four service modules.

---

## 6. REST API Reference

Local base URL:

```text
http://127.0.0.1:5000
```

The academic and feedback APIs are read-only. Chat APIs support creating, retrieving, updating and deleting conversation data.

### 6.1 Health API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health` | Check whether Flask is running. |

### 6.2 Course API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/courses/` | List all courses. |
| GET | `/api/courses/search?q=Neural` | Search by partial name or code. |
| GET | `/api/courses/<course_code>` | Retrieve a specific course. |

### 6.3 Course Implementation API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/courses/<course_code>/implementations` | List course implementations. |

### 6.4 Course Relationship API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/courses/<course_code>/relationships` | List course prerequisites and relationships. |

Both implementation and relationship endpoints are implemented inside `routes/courses.py` and use `course_service.py`.

### 6.5 Curriculum API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/curriculums/` | List available curricula. |
| GET | `/api/curriculums/<curriculum_code>` | Retrieve curriculum metadata. |
| GET | `/api/curriculums/<curriculum_code>/structure` | Retrieve sections and their courses. |

### 6.6 Feedback API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/feedback/<course_code>/summary` | Retrieve average ratings and workload. |
| GET | `/api/feedback/<course_code>/distribution` | Retrieve overall rating distribution. |

### 6.7 Chat API

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/chat/sessions` | Create an anonymous session. |
| GET | `/api/chat/sessions/<session_id>` | Retrieve session details. |
| DELETE | `/api/chat/sessions/<session_id>` | Delete a session and its messages. |
| POST | `/api/chat/sessions/<session_id>/messages` | Store a conversation message. |
| GET | `/api/chat/sessions/<session_id>/messages` | Retrieve conversation history. |
| PATCH | `/api/chat/sessions/<session_id>/context` | Partially update session context. |

### 6.8 HTTP Responses

| Status | Meaning |
|---|---|
| `200 OK` | Successful retrieval, update or deletion. |
| `201 Created` | A new session or message was created. |
| `400 Bad Request` | Invalid input, empty search query, invalid JSON, message role or context field. |
| `404 Not Found` | Requested course, curriculum, session or feedback summary does not exist. |

The distribution endpoint returns all five rating categories initialized to zero when a valid course has no synthetic feedback.

The feedback summary endpoint returns 404 when no feedback records exist.

### 6.9 API Summary

| Module | Number of Endpoints |
|---|---:|
| Health | 1 |
| Courses | 3 |
| Curriculum | 3 |
| Course Implementations | 1 |
| Course Relationships | 1 |
| Feedback | 2 |
| Chat | 6 |
| **Total** | **17** |

---

## 7. Feedback Analysis

Numerical feedback analysis is performed in SQLite, not by an LLM.

The current implementation filters for `is_synthetic = 1` and aggregates across implementations of the requested course.

### 7.1 Feedback Summary

| Summary Field | Meaning |
|---|---|
| `course_code` | Unique course code. |
| `course_name` | Course name. |
| `total_feedback` | Number of feedback records. |
| `average_overall` | Mean overall rating (1–5). |
| `average_difficulty` | Mean difficulty rating (1–5). |
| `average_workload` | Mean workload in hours per week. |
| `average_teaching` | Mean teaching rating (1–5). |
| `average_content` | Mean content rating (1–5). |
| `is_synthetic` | Indicates simulated feedback, not actual student experiences. |

### 7.2 Rating Distribution

The summary uses `COUNT()` and `AVG()`.

The distribution groups records by `overall_rating` and counts each group. Python ensures missing rating categories still appear with a zero count.

Example response verified during Postman testing:

```json
{
    "course_code": "TX00EY33",
    "distribution": {
        "1": 2,
        "2": 4,
        "3": 9,
        "4": 6,
        "5": 9
    },
    "is_synthetic": true
}
```

| Rating Group | Count | Percentage |
|---|---:|---:|
| Positive (4–5) | 15 | 50% |
| Neutral (3) | 9 | 30% |
| Negative (1–2) | 6 | 20% |
| **Total** | **30** | **100%** |

Weighted average:

```text
(1×2 + 2×4 + 3×9 + 4×6 + 5×9) / 30 = 3.53
```

The average describes central tendency, while the distribution reveals how ratings are spread.

The feedback summary should report the same average overall rating for this dataset.

### 7.3 Future Qualitative Analysis

```mermaid
flowchart TD
    A[Student Question] --> B[Feedback Agent]

    B --> C[Flask Feedback API]
    B --> D[ChromaDB Retrieval]

    C --> E[(SQLite)]
    E --> F[Numerical Statistics]

    D --> G[Qualitative Feedback Insights]

    F --> H[LLM Response]
    G --> H
```

SQLite provides numerical statistics, while ChromaDB and an LLM will support qualitative feedback analysis.

The qualitative analysis pipeline is not yet implemented.

All current feedback records are synthetic and must not be presented as real Metropolia student feedback.

---

## 8. Anonymous Chat Management

MISA supports anonymous conversations without requiring user accounts or authentication in the local MVP.

Flask owns conversation persistence, while the future FastAPI service will handle AI processing.

### 8.1 Session and Message Data Model

```mermaid
erDiagram
    courses o|--o{ chat_sessions : context
    chat_sessions ||--o{ chat_messages : contains

    chat_sessions {
        TEXT id PK
        INTEGER course_id FK
        TEXT academic_year
        INTEGER study_year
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

Each session can contain multiple messages and optionally reference one active course.

Session identifiers are generated using Python's `uuid4()`.

Deleting a session also deletes its associated messages through SQLite's `ON DELETE CASCADE` constraint.

### 8.2 Session Lifecycle

```mermaid
flowchart TD
    A[Create Session] --> B[Generate UUID]
    B --> C[Store Session in SQLite]
    C --> D[Receive Message]
    D --> E[Store Message]
    E --> F[Update Session Context]
    F --> G[Continue Conversation]
    G --> D
    G --> H[Delete Session]
    H --> I[Delete Associated Messages]
```

### 8.3 Create Session

Endpoint:

```text
POST /api/chat/sessions
```

No request body is required.

Example response:

```json
{
    "id": "a7d92f4b-19e2-4c38-9af1-27f59062d13c",
    "course_id": null,
    "academic_year": null,
    "study_year": null,
    "created_at": "2026-12-04 18:00:00",
    "updated_at": "2026-12-04 18:00:00"
}
```

The UUID and timestamps above are illustrative.

Expected status: `201 Created`.

### 8.4 Message Management

Endpoint:

```text
POST /api/chat/sessions/<session_id>/messages
```

Example user message:

```json
{
    "role": "user",
    "content": "How difficult is Neural Networks?"
}
```

Example assistant message for local testing:

```json
{
    "role": "assistant",
    "content": "Neural Networks requires knowledge of machine learning fundamentals."
}
```

Supported roles:

- `user`
- `assistant`

Empty messages and invalid roles are rejected.

Messages are stored under their corresponding session, and the session's `updated_at` timestamp is updated.

Conversation history is retrieved using:

```text
GET /api/chat/sessions/<session_id>/messages
```

Messages are returned in ascending order of their database IDs.

### 8.5 Structured Conversation Context

Conversation history stores what the student and assistant have said.

Session context stores structured information relevant to the ongoing conversation.

| Field | Example | Purpose |
|---|---|---|
| `course_id` | 33 | Currently discussed course. |
| `academic_year` | 2026-2027 | Relevant academic year. |
| `study_year` | 3 | Student's current study year. |

Endpoint:

```text
PATCH /api/chat/sessions/<session_id>/context
```

Example request:

```json
{
    "course_id": 33,
    "academic_year": "2026-2027",
    "study_year": 3
}
```

Partial updates are supported.

For example:

```json
{
    "study_year": 2
}
```

Only `study_year` changes. Existing course and academic year information remains unchanged.

Explicit `null` values can be used to clear context fields.

Only the predefined context fields are allowed to be updated.

The current API validates integer fields, academic year data type and course foreign key references.

### 8.6 Context-Aware Conversations

Example conversation:

```text
Student: How difficult is Neural Networks?

Assistant: [Provides course information and synthetic feedback insights.]

Student: What should I study before taking it?

Assistant: [Uses the active course context to identify prerequisites.]
```

The future AI Gateway will use the stored course context and conversation history to understand references such as "it" without repeatedly asking the student to identify the course.

Automatic context extraction and AI-generated responses are not yet implemented.

### 8.7 Future Chat Integration

```mermaid
sequenceDiagram
    participant U as Student
    participant F as Flask Backend
    participant DB as SQLite
    participant AI as FastAPI AI Service

    U->>F: Send message
    F->>DB: Store user message
    F->>DB: Retrieve history and context
    DB-->>F: History and context
    F->>AI: Message and conversation context
    AI->>F: Retrieve academic information if needed
    F-->>AI: Structured information
    AI-->>F: Response and context updates
    F->>DB: Store assistant response
    F->>DB: Update session context if needed
    F-->>U: Return assistant response
```

This sequence represents the planned integration, not the current implementation.

---

## 9. Running and Testing

### 9.1 Start Flask

From the project root on macOS/Linux:

```bash
source .venv/bin/activate
python -m backend.app
```

Flask runs locally on port 5000 with debug mode enabled for development only.

### 9.2 Initialize Database and Import Data

For initialization on a fresh checkout with the required data files available:

```bash
pip install -r requirements.txt

python -m backend.database.db

python -m ingestion.import_academic_data

python -m ingestion.import_feedback

python -m ingestion.import_relationships
```

### 9.3 Postman Collection

Collection name: `MISA API`

Collection variables:

| Variable | Value |
|---|---|
| `base_url` | `http://127.0.0.1:5000` |
| `session_id` | UUID returned by the Create Session endpoint. |

### Collection Structure

```text
MISA API
├── GET Health Check
│
├── Courses/
│   ├── GET Get All Courses
│   ├── GET Get Course By Code
│   └── GET Search Courses
│
├── Curriculum/
│   ├── GET Get All Curriculums
│   ├── GET Get Curriculum By Code
│   └── GET Get Curriculum Structure
│
├── Course Implementations/
│   └── GET Get Course Implementations
│
├── Course Relationships/
│   └── GET Get Course Relationships
│
├── Feedback/
│   ├── GET Get Feedback Summary
│   └── GET Get Rating Distribution
│
└── Chat/
    ├── POST Create Session
    ├── GET Get Session
    ├── POST Add Message
    ├── GET Get Messages
    ├── PATCH Update Context
    └── DELETE Delete Session
```

### 9.4 Academic and Feedback API Tests

| Request | Method | URL |
|---|---|---|
| Health Check | GET | `{{base_url}}/api/health` |
| Get All Courses | GET | `{{base_url}}/api/courses/` |
| Get Course By Code | GET | `{{base_url}}/api/courses/TX00EY33` |
| Search Courses | GET | `{{base_url}}/api/courses/search?q=Neural` |
| Get All Curriculums | GET | `{{base_url}}/api/curriculums/` |
| Get Curriculum By Code | GET | `{{base_url}}/api/curriculums/TXL24S1` |
| Get Curriculum Structure | GET | `{{base_url}}/api/curriculums/TXL24S1/structure` |
| Get Course Implementations | GET | `{{base_url}}/api/courses/TX00EY33/implementations` |
| Get Course Relationships | GET | `{{base_url}}/api/courses/TX00EY33/relationships` |
| Get Feedback Summary | GET | `{{base_url}}/api/feedback/TX00EY33/summary` |
| Get Rating Distribution | GET | `{{base_url}}/api/feedback/TX00EY33/distribution` |

Expected status for these valid requests: `200 OK`.

### 9.5 Chat API Tests

| Request | Method | URL | Expected Status |
|---|---|---|---|
| Create Session | POST | `{{base_url}}/api/chat/sessions` | 201 |
| Get Session | GET | `{{base_url}}/api/chat/sessions/{{session_id}}` | 200 |
| Add Message | POST | `{{base_url}}/api/chat/sessions/{{session_id}}/messages` | 201 |
| Get Messages | GET | `{{base_url}}/api/chat/sessions/{{session_id}}/messages` | 200 |
| Update Context | PATCH | `{{base_url}}/api/chat/sessions/{{session_id}}/context` | 200 |
| Delete Session | DELETE | `{{base_url}}/api/chat/sessions/{{session_id}}` | 200 |

After creating a session, copy the returned UUID into the `session_id` collection variable.

For Add Message and Update Context requests, select:

```text
Body → raw → JSON
```

### 9.6 Manual Testing Results

| Test | Status |
|---|---|
| Backend health check | Passed |
| Course retrieval | Passed |
| Course search | Passed |
| Curriculum retrieval | Passed |
| Curriculum structure | Passed |
| Course implementations | Passed |
| Course relationships | Passed |
| Feedback distribution | Passed |
| Create anonymous session | Passed |
| Retrieve session | Passed |
| Store user message | Passed |
| Store assistant message | Passed |
| Retrieve conversation history | Passed |
| Update session context | Passed |
| Delete session | Passed |
| Retrieve deleted session (404) | Passed |

All eight chat test cases were reported as successful during manual Postman testing.

The feedback summary endpoint is implemented, but its actual JSON response was not supplied for independent verification against the rating distribution.

Automated tests and comprehensive edge-case testing remain pending.

---

## 10. Connection to the Future AI Service

### 10.1 Planned System Integration

```mermaid
flowchart TD
    A[React Frontend] <--> B[Flask Backend]

    B <--> C[(SQLite)]
    B <--> D[FastAPI AI Service]

    subgraph AI Service
        D --> E[AI Gateway]
        E --> F[Main Orchestrator]

        F --> G[Course Agent]
        F --> H[Feedback Agent]
        F --> I[Study Advisor Agent]

        G --> J[Tools / MCP]
        H --> J
        I --> J

        G --> K[RAG]
        H --> K
        I --> K
    end

    J --> B
    K <--> L[(ChromaDB)]
```

The Flask backend is responsible for:

- Structured academic information
- Curriculum management
- Course implementations and relationships
- Numerical feedback statistics
- Anonymous session management
- Conversation history and context persistence

The FastAPI AI service will be responsible for:

- Intent and entity extraction
- Course identification and clarification
- Tool calling
- Semantic retrieval
- LLM-based reasoning
- Specialist agent orchestration
- Response generation

### 10.2 Structured and Unstructured Information

| Information | Technology |
|---|---|
| Course metadata | SQLite |
| Curriculum structure | SQLite |
| Course prerequisites | SQLite |
| Feedback ratings and statistics | SQLite |
| Conversation history | SQLite |
| Structured session context | SQLite |
| Detailed course descriptions | ChromaDB (planned) |
| Learning objectives and assessment information | ChromaDB (planned) |
| Semantic feedback retrieval | ChromaDB (planned) |

SQLite provides deterministic facts and calculations.

ChromaDB will support semantic retrieval of authorized course knowledge and sanitized feedback comments.

The AI layer can combine both sources without relying on an LLM to calculate statistics.

Access to real student feedback has not been established. The MVP uses synthetic feedback records.

---

## 11. Design Decisions

| Decision | Reason |
|---|---|
| Flask as the main backend | Separates application logic and data management from AI processing. |
| FastAPI as an independent AI service | Supports a modular AI architecture. |
| SQLite for structured information | Lightweight and sufficient for the current MVP. |
| Flask Blueprints | Separates API modules and improves maintainability. |
| Service-layer architecture | Keeps database queries separate from HTTP routes. |
| SQL-based statistical calculations | Deterministic results without LLM token costs. |
| UUID-based anonymous sessions | Supports conversations without requiring user accounts. |
| Partial context updates | Preserves existing session information. |
| One active course per session | Simplifies context management for the MVP. |
| Separate course and implementation codes | Supports changes in course offerings over time. |
| Synthetic student feedback | Avoids dependence on private student feedback data during development. |
| Separate relational and vector databases | Supports structured queries and semantic retrieval. |

---

## 12. Current Limitations

### Academic Information

- Some course records have no course code.
- Implementation metadata such as `academic_year` and `study_period` may be null.
- Missing academic information is intentionally not invented.
- Course search uses basic substring matching rather than fuzzy or semantic search.
- Detailed semantic course retrieval is not yet implemented.

### Feedback Analysis

- All current feedback records are synthetic.
- Feedback is aggregated by course across implementations.
- Academic year and implementation-specific feedback filtering are not yet implemented.
- Qualitative feedback analysis is pending.

### Conversation Management

- Only one active course is maintained in structured session context.
- Complete conversation history is currently stored and retrieved.
- Context-window management and conversation summarization are not yet implemented.
- Automatic session expiration is not yet implemented.
- Academic year and study year validation can be improved.
- AI-based context extraction and response generation are pending.

### Security and Production Readiness

- The local MVP does not require user authentication.
- UUIDs alone do not provide complete session authorization.
- Session access protection must be implemented before public deployment.
- The message endpoint currently accepts both user and assistant roles for local testing. In production, assistant messages must only be generated and stored by trusted backend logic.
- Rate limiting, message size limits and data retention policies are pending.
- Flask debug mode is intended for local development only.
- Automated testing is pending.
- Authorization to use real academic materials and student feedback must be established before production use.

---

## 13. Implementation Status

| Milestone | Status |
|---|---|
| MVP requirements | Completed |
| System architecture | Completed |
| Database ERD | Completed |
| SQLite schema | Implemented |
| Academic data ingestion | Implemented |
| Synthetic feedback ingestion | Implemented |
| Course relationship ingestion | Implemented |
| Flask initialization | Implemented |
| Course service and API | Implemented and manually tested |
| Curriculum service and API | Implemented and manually tested |
| Course implementation API | Implemented and manually tested |
| Course relationship API | Implemented and manually tested |
| Feedback service and API | Implemented; distribution verified |
| Anonymous session management | Implemented and manually tested |
| Conversation history management | Implemented and manually tested |
| Session context management | Implemented and manually tested |
| Backend documentation | Completed |
| Automated backend testing | Pending |
| FastAPI AI service | Next |
| ChromaDB and embedding pipeline | Pending |
| RAG implementation | Pending |
| MCP tools | Pending |
| AI Gateway | Pending |
| Specialist AI agents | Pending |
| Agent orchestration | Pending |
| React frontend | Pending |
| End-to-end integration | Pending |
| Production deployment | Pending |

---

## 14. Next Implementation Phase

The foundational Flask backend is complete for the current local MVP.

The next milestone is AI service implementation.

```mermaid
flowchart TD
    A[Completed Flask Backend]
    A --> B[FastAPI Initialization]
    B --> C[ChromaDB Setup]
    C --> D[Document Chunking and Embeddings]
    D --> E[RAG Pipeline]
    E --> F[Tools and MCP Integration]
    F --> G[AI Gateway]
    G --> H[Specialist Agents]
    H --> I[Agent Orchestration]
    I --> J[Flask and AI Service Integration]
    J --> K[React Frontend]
    K --> L[End-to-End Testing]
```

The AI engineering phase will build upon the existing Flask APIs rather than duplicating database operations inside the AI service.

---

## 15. Related Documentation

| Document | Responsibility |
|---|---|
| [mvp_doc.md](mvp_doc.md) | MVP requirements and project scope. |
| [system_design.md](system_design.md) | Overall system architecture and design decisions. |
| [erd.md](erd.md) | Database relationships, fields and keys. |
| [backend_implementation.md](backend_implementation.md) | Flask backend implementation and API documentation. |

---

Documentation scope: This document reflects the implementation and test results shared during development. It is not an independent audit of the local repository. Planned AI components are explicitly distinguished from implemented backend functionality.