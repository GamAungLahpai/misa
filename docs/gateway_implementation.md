# MISA — AI Gateway

[Documentation Index](README.md)

## Overview

The Gateway is MISA's lightweight request-understanding layer.

It classifies student intent, extracts academic references,
evaluates request complexity, and validates course identities.

The Gateway does not generate academic answers.

## Architecture

```mermaid
flowchart LR
    Q[Current Question] --> L[LLM Classifier]
    H[Conversation History] --> L
    C[Active Course] --> L

    L --> V[Pydantic Validation]
    V --> R[Course Resolver]
    R <--> M[MCP Course Search]

    R --> D{Sufficient Context?}
    D -->|No| CL[Clarification]
    D -->|Yes| G[Gateway Result]

    G --> O[Orchestrator]
    CL --> O
```

The Gateway uses GPT-OSS 20B by default.

## Module Structure

| Module | Responsibility |
|---|---|
| `gateway/schemas.py` | Structured classification contract |
| `gateway/classifier.py` | Intent, reference, and complexity extraction |
| `gateway/course_resolver.py` | Course identity validation |
| `gateway/gateway.py` | Route selection and clarification handling |
| `prompts/gateway_prompt.py` | Classification instructions |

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
    "requires_planning": false
}
```

Intent, academic references, and complexity are evaluated
in the same structured inference operation.

Strict JSON schemas and Pydantic validation ensure
structural correctness.

The shared LLM layer provides a corrective retry for
recognized provider-side JSON validation failures.

## Intent Routing

| Intent | Suggested Route |
|---|---|
| `course_info` | `course_agent` |
| `feedback_analysis` | `feedback_agent` |
| `study_advice` | `study_advisor_agent` |
| `academic_planning` | `study_advisor_agent` |
| `general` | Direct general response |
| `out_of_scope` | Direct scope response |

## Complexity Evaluation

| Request | Expected Planning |
|---|---|
| Course credits or prerequisites | No |
| Multiple factual questions about one course | No |
| Feedback summary for one course | No |
| Comparison between courses | Yes |
| Combined academic information and feedback | Yes |
| Complex academic planning | Yes |

Direct specialist execution is preferred when sufficient.

The orchestrator makes the final execution decision based
on the planning indicator and resolved course references.

## Course Resolution

Course references are validated through the MCP
`search_courses` tool.

Resolution supports exact case-insensitive matches
and unique search results.

| Outcome | Behaviour |
|---|---|
| `resolved` | Return validated course |
| `ambiguous` | Request clarification |
| `not_found` | Request a more specific reference |
| `missing_course_code` | Report unavailable identity |

LLM-generated course identifiers are not accepted without
validation.

Feedback analysis requires an identifiable course.

## Conversational Context

The classifier receives:

- Current question.
- Optional active course.
- Up to ten recent conversation messages.

Explicit references take priority over historical references.

The classification prompt supports informal language,
grammatical mistakes, incomplete sentences, and follow-up
questions.

Conceptual academic questions do not necessarily require
a corresponding course record.

Previous assistant messages provide context rather than
authoritative academic evidence.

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

Validated course records are forwarded to the orchestrator
and relevant specialists.

## Limitations

- Classification accuracy may vary between model responses.
- Schema validation does not guarantee semantic correctness.
- Ambiguous course references may require clarification.
- Course resolution depends on available academic data.
- Conversation context is limited to recent messages.
- Academic-year filtering is not supported by every retrieval tool.
- Prompt-based scope restrictions are not a security guarantee.

## Related Documentation

- [LLM Implementation](llm_implementation.md)
- [Agent Orchestration](orchestration_implementation.md)
- [Chat API and Memory](chat_memory_implementation.md)