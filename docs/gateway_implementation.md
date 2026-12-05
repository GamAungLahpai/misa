# MISA — AI Gateway

[Documentation Index](README.md)

## Overview

The Gateway is MISA's request-understanding layer.

It classifies student intent, extracts academic references, evaluates request complexity, and validates course identities before specialist execution.

The Gateway does not generate academic answers.

## Architecture

```mermaid
flowchart TD
    Q[Current Question] --> L[LLM Classifier]
    H[Conversation History] --> L
    C[Active Course] --> L

    L --> V[Pydantic Validation]
    V --> R[Course Resolver]
    R <--> M[MCP Course Search]

    R --> D{Sufficient Valid Context?}
    D -->|No| CL[Clarification]
    D -->|Yes| G[Gateway Result]

    G --> O[Orchestrator]
```

## Module Structure

```text
ai_service/gateway/
├── schemas.py
├── classifier.py
├── course_resolver.py
└── gateway.py
```

| Module | Responsibility |
|---|---|
| `schemas.py` | Structured classification contract |
| `classifier.py` | Intent, entity, and complexity extraction |
| `course_resolver.py` | Course identity validation |
| `gateway.py` | Route selection and clarification handling |

Classification instructions are maintained in `prompts/gateway_prompt.py`.

## Structured Classification

The `GatewayResult` schema defines:

| Field | Type |
|---|---|
| `intent` | Restricted string literal |
| `course_references` | `list[str]` |
| `academic_year` | `str \| None` |
| `requires_planning` | `bool` |

Example:

```json
{
    "intent": "course_info",
    "course_references": ["Neural Networks"],
    "academic_year": null,
    "requires_planning": true
}
```

Intent and complexity are evaluated in the same structured LLM call.

## Intent Routing

| Intent | Suggested Route |
|---|---|
| `course_info` | `course_agent` |
| `feedback_analysis` | `feedback_agent` |
| `study_advice` | `study_advisor_agent` |
| `academic_planning` | `study_advisor_agent` |
| `general` | Direct general response |
| `out_of_scope` | Direct scope response |

The orchestrator determines whether the suggested route should be executed directly or expanded into a multi-agent plan.

## Course Resolution

Course references are validated using the MCP `search_courses` tool.

Resolution supports exact case-insensitive matches and unique search results.

| Outcome | Behaviour |
|---|---|
| `resolved` | Return the validated course record |
| `ambiguous` | Request course clarification |
| `not_found` | Request a more specific reference |
| `missing_course_code` | Report unavailable course identity |

LLM-generated course identifiers are not accepted without validation.

Feedback analysis requires an identifiable course.

## Conversational Context

The classifier receives the current question, optional active course, and recent conversation history.

Explicit references in the current request take priority over historical references.

Conversation history supports follow-up questions without introducing an additional inference call.

Previous assistant messages are treated as contextual information rather than authoritative academic evidence.

## Gateway Interface

```python
async def process_request(
    question: str,
    active_course: str | None = None,
    conversation_history: list[dict[str, str]] | None = None
) -> dict:
    ...
```

The result contains:

- `intent`
- `route`
- `courses`
- `academic_year`
- `requires_planning`
- `clarification`

Validated course records are forwarded to the orchestrator and specialist agents.

## Design Decisions and Limitations

- Lightweight inference separates request understanding from reasoning.
- Pydantic provides schema validation.
- Deterministic course resolution reduces invented identifiers.
- Complexity evaluation avoids unnecessary multi-agent planning.
- Course abbreviations and ambiguous references may require clarification.
- Classification accuracy can vary between model responses.
- Missing records do not establish that a course is absent from the complete institutional curriculum.

## Related Documentation

- [LLM Implementation](llm_implementation.md)
- [Agent Orchestration](orchestration_implementation.md)
- [Chat API and Memory](chat_memory_implementation.md)