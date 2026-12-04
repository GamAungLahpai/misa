# MISA — Backend Implementation

## 1. Overview

MISA (Metropolia Intelligent Senior Assistant) is an academic guidance proof of concept. Its Flask backend manages structured academic information and synthetic student feedback in SQLite. The future FastAPI AI service will retrieve this information through controlled APIs rather than directly querying the database.

The current backend supports course search, curriculum navigation, course implementations, course relationships and numerical feedback analysis. No LLM is required for these operations.

## 2. Backend Architecture

```mermaid
flowchart LR
    A[Postman / future clients] --> B[Flask REST API]
    B --> C[Service Layer]
    C --> D[Database Access]
    D <--> E[(SQLite)]
```

| Layer | Responsibility |
|---|---|
| `app.py` | Creates the Flask application and registers Blueprints. |
| `routes/` | Defines HTTP endpoints, validates inputs and returns JSON responses. |
| `services/` | Implements application logic, SQL queries and statistical calculations. |
| `database/` | Manages SQLite connections and schema initialization. |
| `ingestion/` | Imports academic metadata, course relationships and synthetic feedback. |

Flask Blueprints separate API modules without requiring multiple Flask applications. SQL parameters are bound using `?` placeholders rather than concatenating user input into SQL statements. Database connections use `sqlite3.Row` for conversion to dictionaries and enable foreign key enforcement.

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
│   │   └── feedback.py
│   └── services/
│       ├── course_service.py
│       ├── curriculum_service.py
│       └── feedback_service.py
├── ingestion/
│   ├── import_academic_data.py
│   ├── import_feedback.py
│   └── import_relationships.py
├── data/
│   ├── raw_data.txt
│   ├── cleaned.md
│   └── synthetic_feedback.json
├── storage/sqlite/misa.db
├── docs/
│   ├── erd.md
│   ├── system_design.md
│   └── backend_implementation.md
└── requirements.txt
```

This tree shows the files relevant to this milestone, not the entire repository. Raw academic materials and local database files should remain excluded from public version control.

## 4. Database and Data Ingestion

The MVP focuses on curriculum `TXL24S1` (Information Technology, Software Engineering: Machine Learning, 240 ECTS). It includes detailed metadata for 18 course implementations and a designed dataset of 540 synthetic feedback records (30 per implementation).

| Table | Purpose |
|---|---|
| `curriculums` | Degree programme metadata. |
| `curriculum_sections` | Study categories and required credits. |
| `courses` | Course codes, names and ECTS credits. |
| `curriculum_courses` | Links courses to curriculum sections. |
| `course_implementations` | Specific offerings of courses. |
| `course_relationships` | Prerequisites, parallel courses and other dependencies. |
| `course_feedback` | Synthetic ratings, workload and comments. |
| `chat_sessions` | Anonymous conversation context (schema ready; API pending). |
| `chat_messages` | Conversation history (schema ready; API pending). |

See [erd.md](erd.md) for the full entity relationships, fields and keys.

```mermaid
flowchart LR
    A[Cleaned academic data] --> D[Academic importer]
    B[Synthetic feedback JSON] --> E[Feedback importer]
    C[Defined course relationships] --> F[Relationship importer]
    D --> G[(SQLite)]
    E --> G
    F --> G
```

Academic data is imported before feedback and relationships so foreign key references can be resolved. Course codes identify courses; implementation codes identify specific offerings, e.g. `TX00EY33` versus `TX00EY33-3009`.

## 5. Service Layer

| Module | Function | Responsibility |
|---|---|---|
| `course_service.py` | `get_all_courses()` | List course records. |
| | `get_course_by_code(course_code)` | Retrieve one course by code. |
| | `search_courses(query)` | Search names or codes using SQL `LIKE`. |
| | `get_course_implementations(course_code)` | Retrieve offerings for a course. |
| | `get_course_relationships(course_code)` | Retrieve relationships in both directions. |
| `curriculum_service.py` | `get_all_curriculums()` | List available curricula. |
| | `get_curriculum_by_code(curriculum_code)` | Retrieve curriculum metadata. |
| | `get_curriculum_structure(curriculum_code)` | Return curriculum, sections and nested course lists. |
| `feedback_service.py` | `get_feedback_summary(course_code)` | Calculate count and average ratings/workload. |
| | `get_rating_distribution(course_code)` | Count overall ratings in each category (1–5). |

These functions keep SQL and data processing separate from HTTP request handling.

## 6. REST API Reference

Local base URL: `http://127.0.0.1:5000`

All endpoints implemented so far are read-only (`GET`).

| Endpoint | Purpose |
|---|---|
| `/api/health` | Check whether Flask is running. |
| `/api/courses/` | List all courses. |
| `/api/courses/search?q=Neural` | Search by partial name or code. |
| `/api/courses/<course_code>` | Retrieve a specific course. |
| `/api/courses/<course_code>/implementations` | List course implementations. |
| `/api/courses/<course_code>/relationships` | List course relationships. |
| `/api/curriculums/` | List available curricula. |
| `/api/curriculums/<curriculum_code>` | Retrieve curriculum metadata. |
| `/api/curriculums/<curriculum_code>/structure` | Retrieve sections and their courses. |
| `/api/feedback/<course_code>/summary` | Retrieve average ratings and workload. |
| `/api/feedback/<course_code>/distribution` | Retrieve overall rating distribution. |

### HTTP responses

| Status | Meaning |
|---|---|
| `200 OK` | Successful request, including valid empty lists. |
| `400 Bad Request` | Required search query is empty or missing. |
| `404 Not Found` | Course or curriculum does not exist, or feedback summary has no records. |

The distribution endpoint returns all five rating categories initialized to zero when a valid course has no synthetic feedback. This differs from the summary endpoint, which returns 404 in that case.

## 7. Feedback Analysis

Numerical feedback analysis is performed in SQLite, not by an LLM. The current implementation filters for `is_synthetic = 1` and aggregates across implementations of the requested course.

| Summary field | Meaning |
|---|---|
| `total_feedback` | Number of feedback records. |
| `average_overall` | Mean overall rating (1–5). |
| `average_difficulty` | Mean difficulty rating (1–5). |
| `average_workload` | Mean workload in hours per week. |
| `average_teaching` | Mean teaching rating (1–5). |
| `average_content` | Mean content rating (1–5). |
| `is_synthetic` | Indicates simulated feedback, not actual student experiences. |

### Rating distribution

The summary uses `COUNT()` and `AVG()`; the distribution groups records by `overall_rating` and counts each group. Python ensures that missing rating categories still appear with a zero count.

Example response verified by the developer in Postman:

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

| Rating group | Count | Percentage |
|---|---:|---:|
| Positive (4–5) | 15 | 50% |
| Neutral (3) | 9 | 30% |
| Negative (1–2) | 6 | 20% |
| **Total** | **30** | **100%** |

Weighted mean: `(1×2 + 2×4 + 3×9 + 4×6 + 5×9) / 30 = 3.53` (rounded). The feedback summary should report this same `average_overall` for the supplied distribution. The average describes central tendency; the distribution reveals how ratings are spread.

These results are simulated and must not be presented as real Metropolia feedback.

## 8. Running and Testing

From the project root on macOS/Linux:

```bash
source .venv/bin/activate
python -m backend.app
```

Flask runs locally on port 5000 with debug mode enabled for development only.

For initialization on a fresh checkout with the required data files available:

```bash
pip install -r requirements.txt
python -m backend.database.db
python -m ingestion.import_academic_data
python -m ingestion.import_feedback
python -m ingestion.import_relationships
```

### Postman collection

Collection name: `MISA API`  
Collection variable: `base_url = http://127.0.0.1:5000`

| Folder | Saved request / test URL (GET) |
|---|---|
| Root | Health Check — `{{base_url}}/api/health` |
| Courses | Get All Courses — `{{base_url}}/api/courses/` |
| | Get Course By Code — `{{base_url}}/api/courses/TX00EY33` |
| | Search Courses — `{{base_url}}/api/courses/search?q=Neural` |
| | Get Course Implementations — `{{base_url}}/api/courses/TX00EY33/implementations` |
| | Get Course Relationships — `{{base_url}}/api/courses/TX00EY33/relationships` |
| Curriculum | Get All Curriculums — `{{base_url}}/api/curriculums/` |
| | Get Curriculum By Code — `{{base_url}}/api/curriculums/TXL24S1` |
| | Get Curriculum Structure — `{{base_url}}/api/curriculums/TXL24S1/structure` |
| Feedback | Get Feedback Summary — `{{base_url}}/api/feedback/TX00EY33/summary` |
| | Get Rating Distribution — `{{base_url}}/api/feedback/TX00EY33/distribution` |

### Validation completed so far

- Health and initial course endpoints: developer reported all returned 200.
- Curriculum service and routes: developer reported successful operation.
- Course implementations and relationships: actual JSON responses were reviewed. Neural Networks has a prerequisite relationship to Data Handling and Machine Learning and a parallel relationship with Neural Network Project. In stored relationships, the source depends on the target for a prerequisite.
- Feedback distribution: returned JSON contains the expected code, five rating categories, 30 records and synthetic indicator.
- Feedback summary: implemented; compare its count and average against the distribution above. Its actual JSON output was not supplied for independent review.

Suggested additional tests: unknown course/curriculum codes, empty search query, valid courses with no feedback, and comparison of summary statistics with rating distribution. Automated tests are not yet documented as completed.

## 9. Connection to the Future AI Service

```mermaid
flowchart TD
    A[Student question] --> B[AI gateway / specialist agents]
    B --> C[Flask API]
    C --> D[(SQLite)]
    B --> E[(ChromaDB)]
    D --> F[Structured facts and statistics]
    E --> G[Retrieved course knowledge and feedback text]
    F --> H[AI response]
    G --> H
```

This is the planned architecture, not yet an implemented integration. SQLite provides deterministic facts and calculations. ChromaDB will support semantic retrieval of authorized course knowledge and sanitized feedback comments. The AI layer can combine both sources without having to calculate statistics itself. Access to real student feedback has not been established; the MVP uses synthetic records.

## 10. Current Limitations and Next Steps

- Some course records have no course code; course-code endpoints cannot address those records directly.
- Implementation metadata such as `academic_year` and `study_period` may be null. Missing values are intentionally not invented.
- Feedback is currently aggregated by course across implementations, not by academic year or implementation.
- Course search is basic substring matching, not fuzzy or semantic search.
- No user authentication is planned for the anonymous MVP. Public deployment will require appropriate session protection, rate limits and data retention rules.
- The local development configuration is not production-ready.

| Milestone | Status |
|---|---|
| SQLite schema and ingestion | Implemented |
| Flask initialization | Implemented |
| Course, curriculum and relationship APIs | Implemented; manually tested |
| Feedback API | Implemented; distribution verified |
| Anonymous chat session and message APIs | Next |
| FastAPI AI service | Pending |
| ChromaDB ingestion and retrieval | Pending |
| AI gateway, tools/MCP and specialist agents | Pending |
| React frontend integration | Pending |

The next implementation milestone is anonymous chat session management using the existing `chat_sessions` and `chat_messages` tables.

---

Documentation scope: this milestone document reflects the code and responses shared during development. It is not a live audit of the local repository or a replacement for the ERD and system design documents.
