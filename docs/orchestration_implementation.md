# MISA — Hybrid Agent Orchestration

[Documentation Index](README.md)

## Overview

MISA combines deterministic routing with LLM-driven planning, concurrent specialist execution, and response synthesis.

The architecture follows a bounded Plan-and-Execute approach implemented with Python, Pydantic, Groq, and A2A.

Simple requests bypass unnecessary planning and synthesis. Complex requests activate only the specialists relevant to the student's question.

## Architecture

```mermaid
flowchart LR
    Q[Question and Student Context] --> O[Orchestrator]
    O <--> G[AI Gateway]

    O --> D{Execution Strategy}

    D -->|General or clarification| R[Response]
    D -->|Simple academic request| A[Direct A2A Call]
    D -->|Complex request| P[Agent Planner]

    P --> E[Concurrent Plan Executor]

    A --> S[Specialist]
    E --> C[Course Agent]
    E --> F[Feedback Agent]
    E --> SA[Study Advisor]

    S --> R

    C --> Y[Response Synthesizer]
    F --> Y
    SA --> Y

    Y --> R
```

## Module Structure

```text
ai_service/orchestration/
├── orchestrator.py
├── planner.py
├── executor.py
└── synthesizer.py
```

| Module | Responsibility |
|---|---|
| `orchestrator.py` | Coordinate request processing and execution strategy |
| `planner.py` | Generate and validate specialist tasks |
| `executor.py` | Execute independent A2A calls concurrently |
| `synthesizer.py` | Combine available specialist responses |

## Execution Strategies

| Request Type | Strategy |
|---|---|
| General or out-of-scope | Direct response |
| Missing academic context | Clarification |
| Simple academic question | Single specialist |
| Compound or multi-course question | Structured planning |

The planning decision combines LLM-based complexity evaluation with a deterministic safeguard:

```python
def requires_planning(gateway_result):
    return (
        gateway_result["requires_planning"]
        or len(gateway_result["courses"]) > 1
    )
```

Clarification and non-specialist response paths take precedence over planning.

## Structured Planning

The Planner receives the current question, validated courses, suggested route, academic year, and student context.

It produces an `ExecutionPlan` validated using Pydantic.

```mermaid
classDiagram
    class ExecutionPlan {
        +list~PlanStep~ steps
    }

    class PlanStep {
        +str agent_id
        +str question
    }

    class AgentResult {
        +str agent_id
        +str question
        +str answer
        +bool success
        +str error
    }

    ExecutionPlan *-- PlanStep
    PlanStep ..> AgentResult : produces
```

### Planning Constraints

- Minimum one task and maximum three tasks.
- Only registered and available specialists.
- No duplicate specialist assignments.
- Nonempty task questions.
- Feedback Agent available when exactly one course is resolved.
- Independent tasks suitable for concurrent execution.

Conversation history allows the Planner to incorporate relevant academic goals and previously stated learning difficulties into specialist tasks.

### Example Execution Plan

```json
{
    "steps": [
        {
            "agent_id": "course_agent",
            "question": "What are the prerequisites for Neural Networks?"
        },
        {
            "agent_id": "study_advisor_agent",
            "question": "How should a student who struggles with mathematics prepare for Neural Networks?"
        }
    ]
}
```

## Concurrent Execution

The Plan Executor constructs an `AgentRequest` for each step and delegates through the shared A2A client.

Independent tasks execute concurrently using `asyncio.gather()`.

Each task returns an `AgentResult` containing its answer, success indicator, and optional error.

Individual planned-task failures are captured without discarding successful results from other specialists.

## Response Synthesis

The Synthesizer receives the original question, student context, available specialist answers, and unavailable information.

A single successful result from a one-step plan is returned directly. Multi-step plans can synthesize successful responses while accounting for partial failures.

If no usable specialist response exists, a fallback response is returned.

Direct single-agent execution bypasses both planning and synthesis.

## Multi-Agent Sequence

```mermaid
sequenceDiagram
    participant U as Caller
    participant O as Orchestrator
    participant G as Gateway
    participant P as Planner
    participant E as Executor
    participant C as Course Agent
    participant F as Feedback Agent
    participant S as Study Advisor
    participant Y as Synthesizer

    U->>O: Question and context
    O->>G: Classify and validate
    G-->>O: Gateway result

    O->>P: Generate execution plan
    P-->>O: Validated tasks

    O->>E: Execute plan

    par Course information
        E->>C: A2A request
        C-->>E: Course response
    and Feedback analysis
        E->>F: A2A request
        F-->>E: Feedback response
    and Study guidance
        E->>S: A2A request
        S-->>E: Study recommendation
    end

    E-->>O: Agent results
    O->>Y: Original question and results
    Y-->>O: Synthesized response
    O-->>U: Answer and metadata
```

This sequence illustrates a three-specialist plan. Actual plans may contain fewer tasks.

## Orchestrator Interface

```python
async def orchestrate_request(
    question: str,
    active_course: str | None = None,
    student_context: dict | None = None
) -> dict:
    ...
```

The returned dictionary contains:

- `answer`
- `intent`
- `route`
- `courses`
- `academic_year`

Multi-step execution is identified by the `multi_agent` route. Routing metadata does not establish that every selected specialist succeeded.

## Design Patterns

| Pattern | Application |
|---|---|
| Mediator | Orchestrator coordinates independent components |
| Router | Gateway determines intent and complexity |
| Plan-and-Execute | Planning is separated from execution |
| Scatter-Gather | Concurrent delegation and result collection |
| Aggregator | Response synthesis |
| Facade | Shared A2A communication |
| Composition | Shared and role-specific prompts |

## Verification

| Request | Observed Route |
|---|---|
| Course credits | `course_agent` |
| Course difficulty | `feedback_agent` |
| Course preparation | `study_advisor_agent` |
| Combined academic question | `multi_agent` |

Local tests also demonstrated context-aware planning using a student's previously stated mathematics difficulty.

## Limitations

- Plans support independent tasks rather than dependent task graphs.
- Autonomous specialist-to-specialist delegation is not implemented.
- Classification and planning decisions may vary between model responses.
- Multi-course feedback analysis requires alternative specialist logic.
- Provider rate limits and service failures require stronger handling.
- Correct routing does not guarantee factual correctness.

## Related Documentation

- [AI Gateway](gateway_implementation.md)
- [A2A Implementation](a2a_implementation.md)
- [LLM Implementation](llm_implementation.md)
- [Chat API and Memory](chat_memory_implementation.md)