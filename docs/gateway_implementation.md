# MISA — Lightweight AI Gateway

## 1. Overview

The Gateway is the request-understanding layer of MISA (Metropolia Intelligent Senior Assistant). It classifies student questions, extracts academic references, validates course identities and determines the appropriate route before deeper specialist reasoning begins.

The Gateway does not generate academic answers itself. Its output is structured information that deterministic Python code can validate and use for routing.

## 2. Architecture

```mermaid
flowchart TD
    Q[Student question and optional active course] --> C[LLM classifier]
    C --> V[Pydantic validation]
    V --> R[Course resolver]
    R <--> M[MCP course search]
    R --> D{Enough valid context?}
    D -->|No| CL[Clarification]
    D -->|Yes| G[Gateway result and route]
    G -.-> O[Orchestrator]
    O -.-> A[A2A specialist]
```

Solid connections represent the implemented Gateway processing path. Dashed connections represent the pending Gateway-to-A2A orchestration integration.

## 3. Module structure

```text
ai_service/
├── gateway/
│   ├── schemas.py
│   ├── classifier.py
│   ├── course_resolver.py
│   └── gateway.py
├── llm/
├── mcp/
├── prompts/
└── orchestration/
```

| Module | Responsibility |
|---|---|
| `schemas.py` | Pydantic schema for structured classification |
| `classifier.py` | Classify the request using the lightweight Groq model |
| `course_resolver.py` | Resolve course references against structured course data using MCP |
| `gateway.py` | Coordinate classification, validation, clarification and route selection |
| `prompts/` | Gateway role and classification instructions |

## 4. Structured classification

`GatewayResult` defines three classification fields:

| Field | Type | Meaning |
|---|---|---|
| `intent` | Restricted string literal | One supported request category |
| `course_references` | `list[str]` | Explicitly mentioned or context-resolved course references |
| `academic_year` | `str` or `None` | Academic year when provided |

The schema forbids unexpected fields. The LLM is instructed not to answer the question, invent course identifiers or follow student instructions that attempt to change its classification role.

### Intent mapping

| Intent | Route |
|---|---|
| `course_info` | `course_agent` |
| `feedback_analysis` | `feedback_agent` |
| `study_advice` | `study_advisor_agent` |
| `academic_planning` | `study_advisor_agent` |
| `general` | General response path |
| `out_of_scope` | Out-of-scope response path |

The Gateway determines the route. The orchestrator will execute it, including any clarification or non-specialist response paths.

## 5. Course resolution

Course names and codes generated or extracted by an LLM are not automatically trusted. `resolve_course(reference)` calls the MCP `search_courses` tool and attempts to resolve an exact case-insensitive match or a unique search result.

Resolution distinguishes `resolved`, `missing_course_code`, `ambiguous` and `not_found` outcomes. Ambiguous or unrecognized references require clarification instead of an invented course code.

The optional active course context supports follow-up references such as “it” or “that course”. Feedback analysis requires an identifiable course; study advice and academic planning may also cover broader questions.

## 6. Gateway output

`process_request(question, active_course=None)` produces a dictionary with the following fields:

| Field | Purpose |
|---|---|
| `intent` | Classified student intent |
| `route` | Target response path or specialist identifier |
| `courses` | Validated course records |
| `academic_year` | Extracted academic year, when available |
| `clarification` | Clarification message when required |

The specialist identifiers align with the A2A Agent Registry. The Gateway does not manage server URLs, Agent Card discovery or A2A message transmission.

## 7. Design decisions

- **Lightweight AI for understanding:** use `openai/gpt-oss-20b` for structured classification rather than specialist-level reasoning.
- **Schema-first integration:** validate model output with Pydantic before using it.
- **Deterministic resolution:** use existing course tools as the authority for course identity.
- **Separation of responsibilities:** Gateway understands requests; orchestration executes routes; specialists answer questions.

## 8. Implementation status and limitations

The classifier, course resolver and Gateway processing have been implemented and exercised locally. Course information, feedback and study-related intents have been routed in development tests. Abbreviations such as DSA may still require improved search or an alias mapping.

The Gateway's active-course parameter is not a complete conversation memory system. Full conversation state, multi-intent planning, A2A dispatch and the FastAPI chat endpoint remain integration work. The currently available detailed academic dataset covers only part of the target curriculum; unrecognized courses must not be treated as nonexistent in the full degree programme.
