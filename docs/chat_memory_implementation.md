# MISA — Chat API and Conversational Memory

[Documentation Index](README.md)

## Overview

MISA supports persistent anonymous conversations and short-term contextual understanding.

Flask manages conversation state in SQLite, while FastAPI processes the current question together with relevant academic context and recent messages.

## Architecture

```mermaid
flowchart LR
    U[Client] --> F[Flask Conversation API]
    F --> C[Conversation Service]

    C --> S[Chat Service]
    S <--> DB[(SQLite)]

    C --> A[AI Client]
    A <-->|REST| API[FastAPI Chat API]

    API --> O[Orchestrator]
    O --> G[Context-Aware Gateway]
    O --> P[Context-Aware Planner]
    O --> AG[Specialist Agents]
    O --> Y[Synthesizer]
```

## Module Structure

```text
backend/
├── routes/
│   ├── chat.py
│   └── conversation.py
└── services/
    ├── chat_service.py
    ├── conversation_service.py
    └── ai_client.py

ai_service/
└── api/
    ├── schemas.py
    └── chat.py
```

| Component | Responsibility |
|---|---|
| Chat Service | Session and message persistence |
| Conversation Service | Conversation workflow and context updates |
| AI Client | Flask-to-FastAPI communication |
| FastAPI Chat API | Request validation and AI processing |

## Application Chat API

```text
POST /api/chat/sessions/<session_id>/chat
```

Request:

```json
{
    "question": "How should I prepare for Neural Networks?"
}
```

Response:

```json
{
    "session_id": "example-session-id",
    "answer": "Start by reviewing calculus, linear algebra, and machine learning fundamentals."
}
```

The application response exposes only the session identifier and generated answer.

Other session management endpoints are documented in [Backend Implementation](backend_implementation.md).

## Internal AI API

```text
POST http://127.0.0.1:8000/chat
```

### ChatRequest

| Field | Type |
|---|---|
| `question` | String, 1–4000 characters |
| `active_course` | String or null |
| `student_context` | Dictionary |

Example:

```json
{
    "question": "How should I prepare for it?",
    "active_course": "TX00EY33",
    "student_context": {
        "study_year": 3,
        "conversation_history": [
            {
                "role": "user",
                "content": "I struggle with mathematics."
            }
        ]
    }
}
```

### ChatResponse

| Field | Purpose |
|---|---|
| `answer` | Generated response |
| `intent` | Classified intention |
| `route` | Execution route |
| `courses` | Validated course records |
| `academic_year` | Identified academic year |

Flask uses the returned academic metadata to update persistent session context.

## Conversation Lifecycle

```mermaid
sequenceDiagram
    participant U as Client
    participant F as Flask
    participant DB as SQLite
    participant AI as FastAPI

    U->>F: Send question
    F->>DB: Retrieve session and recent history
    DB-->>F: Conversation context
    F->>DB: Store user message

    F->>AI: Question and context
    Note over AI: Classification, planning, and specialist execution
    AI-->>F: Answer and academic metadata

    F->>DB: Store assistant response
    F->>DB: Update session context

    F-->>U: Final answer
```

History is retrieved before the current question is stored to avoid including the same question twice.

## Memory Architecture

MISA uses structured context and bounded conversational history.

### Structured Context

| Field | Responsibility |
|---|---|
| `course_id` | Active academic course |
| `academic_year` | Relevant academic year |
| `study_year` | Student's study year |

Context update rules:

- Store the course ID when exactly one course is resolved.
- Clear the active course when multiple courses are resolved.
- Preserve the active course when no new course is identified.
- Avoid context updates during clarification.
- Update the academic year when available.

### Conversational History

```mermaid
flowchart LR
    DB[(Complete Message History)] --> W[Latest 10 Messages]
    W --> T[Maximum 1500 Characters per Message]
    T --> C[Student Context]
    C --> AI[AI Processing]
```

The complete conversation remains stored in SQLite.

Only the latest ten user and assistant messages are included in the historical context window, with a maximum of 1500 characters per message.

The current question is supplied separately.

## Context Propagation

```mermaid
flowchart TD
    C[Student Context] --> O[Orchestrator]
    O --> G[Gateway]
    O --> P[Planner]
    O --> A[A2A Client]
    O --> Y[Synthesizer]

    A --> CA[Course Agent]
    A --> FA[Feedback Agent]
    A --> SA[Study Advisor]
```

Context supports course reference resolution, interpretation of follow-up questions, and personalization based on relevant academic goals and learning difficulties.

Previous assistant responses are not authoritative academic evidence and should be verified when necessary.

## Error Handling

| HTTP Status | Meaning |
|---|---|
| 200 | Successful conversation |
| 400 | Invalid request |
| 404 | Unknown conversation session |
| 502 | AI service communication failure |

The internal FastAPI endpoint additionally applies Pydantic validation and handles processing errors.

## Verification

A local multi-turn conversation demonstrated the following behaviours:

| Follow-up | Observed Behaviour |
|---|---|
| What are its prerequisites? | Resolved the previously discussed course |
| How should I prepare based on my weakness? | Recalled the student's mathematics difficulty |
| Which skills should I prioritize for my career? | Recalled the ML Engineer career goal |

Session retrieval also confirmed that the resolved course ID and conversation messages were persisted successfully.

## Limitations

- Memory is limited to the bounded history window and structured session context.
- Long-term student profiles and history summarization are not implemented.
- History is retrieved from SQLite before being truncated in application memory.
- Requests within the same session are not explicitly synchronized.
- External AI requests and message persistence are not atomic.
- Failed AI requests may leave unanswered user messages.
- Authentication, session authorization, and retention controls are required for public deployment.

Relevant conversation context is transmitted to the external LLM provider during inference.

## Related Documentation

- [Backend Implementation](backend_implementation.md)
- [Database Design](erd.md)
- [AI Gateway](gateway_implementation.md)
- [Agent Orchestration](orchestration_implementation.md)