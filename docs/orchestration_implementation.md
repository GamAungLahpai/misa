# MISA — Hybrid Agent Orchestration

[Documentation Index](README.md)

## Overview

MISA combines deterministic routing with LLM-driven planning,
concurrent specialist execution, and response synthesis.

The architecture follows a bounded Plan-and-Execute approach
using Python, Pydantic, Groq, and A2A.

Simple requests bypass unnecessary planning and synthesis,
while complex requests activate relevant specialists.

## Architecture

```mermaid
flowchart LR
    Q[Question and Context] --> O[Orchestrator]
    O <--> G[AI Gateway]

    O --> D{Execution Strategy}

    D -->|General or clarification| R[Response]
    D -->|Simple request| A[Direct A2A Call]
    D -->|Complex request| P[Planner]

    P --> E[Concurrent Executor]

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

| Module | Responsibility |
|---|---|
| `orchestration/orchestrator.py` | Coordinate request processing and execution |
| `orchestration/planner.py` | Generate and validate specialist tasks |
| `orchestration/executor.py` | Execute concurrent A2A requests |
| `orchestration/synthesizer.py` | Combine specialist responses |

## Execution Strategies

| Request Type | Strategy |
|---|---|
| General or out-of-scope | Direct response |
| Missing academic context | Clarification |
| Simple academic question | Single specialist |
| Compound or multi-course question | Structured planning |

Planning is activated when:

```python
gateway_result["requires_planning"] or len(gateway_result["courses"]) > 1
```

Clarification and non-specialist responses take precedence
over planning.

## Structured Planning

The Planner uses GPT-OSS 20B to generate an `ExecutionPlan`
based on the question, validated courses, gateway result,
and student context.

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

Plans are validated using Pydantic and additional
application-level constraints.

### Planning Constraints

- Minimum one and maximum three tasks.
- Only registered and available specialists.
- No duplicate specialist assignments.
- Nonempty task questions.
- Feedback Agent available only when exactly one course is resolved.
- Independent tasks suitable for concurrent execution.

Conversation history supports planning based on previously
stated academic goals and learning difficulties.

## Concurrent Execution

The executor constructs an `AgentRequest` for each task
and delegates through the shared A2A client.

Independent tasks execute concurrently using `asyncio.gather()`.

Individual task failures are captured without discarding
successful responses from other specialists.

## Response Synthesis

The Synthesizer uses GPT-OSS 120B by default to combine
available specialist responses.

| Execution Result | Behaviour |
|---|---|
| Direct specialist execution | Return answer directly |
| Successful one-step plan | Return answer without synthesis |
| Multi-step plan | Synthesize available responses |
| Partial failure | Use successful responses and acknowledge missing information |
| All planned tasks failed | Return a fallback response |

Model rate-limit fallback is handled by the shared LLM layer.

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

    O->>P: Generate plan
    P-->>O: Validated tasks

    O->>E: Execute plan

    par Course information
        E->>C: A2A request
        C-->>E: Response
    and Feedback analysis
        E->>F: A2A request
        F-->>E: Response
    and Study guidance
        E->>S: A2A request
        S-->>E: Response
    end

    E-->>O: Agent results
    O->>Y: Question and results
    Y-->>O: Synthesized response
    O-->>U: Answer and metadata
```

This sequence illustrates a three-specialist plan.
Actual plans may contain fewer tasks.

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

Multi-step execution is identified by the `multi_agent` route.

Routing metadata does not guarantee successful execution
of every selected specialist.

## Performance Monitoring

The orchestrator uses `time.perf_counter()` to measure
execution latency.

| Stage | Measurement |
|---|---|
| Gateway | Classification and course resolution |
| Planner | Execution plan generation |
| Specialist execution | Direct or concurrent A2A execution |
| Synthesis | Response aggregation |
| Total | Overall orchestration latency |

Timing information is recorded in `logs/fastapi.log`
when running through the service launcher.

Performance optimizations include lightweight model selection,
conditional planning, concurrent execution, and bypassing
unnecessary synthesis.

See [LLM Implementation](llm_implementation.md) for model
performance comparisons.

## Design Patterns

| Pattern | Application |
|---|---|
| Mediator | Orchestrator coordination |
| Router | Intent-based execution |
| Plan-and-Execute | Separation of planning and execution |
| Scatter-Gather | Concurrent specialist delegation |
| Aggregator | Response synthesis |
| Facade | Shared A2A communication |

## Verification

| Request | Observed Route |
|---|---|
| Course credits | `course_agent` |
| Course difficulty | `feedback_agent` |
| Course preparation | `study_advisor_agent` |
| Combined academic question | `multi_agent` |

Local tests also demonstrated contextual follow-up questions,
personalized planning, and model rate-limit fallback.

## Limitations

- Plans support independent tasks rather than dependent task graphs.
- Autonomous specialist-to-specialist delegation is not implemented.
- Classification and planning decisions remain probabilistic.
- Multi-course feedback analysis requires additional logic.
- Rate-limit fallback cannot guarantee provider availability.
- Timing measurements do not include complete frontend response latency.
- Correct routing does not guarantee factual correctness.

## Related Documentation

- [AI Gateway](gateway_implementation.md)
- [A2A Implementation](a2a_implementation.md)
- [LLM Implementation](llm_implementation.md)
- [Chat API and Memory](chat_memory_implementation.md)
- [Running Guide](running_guide.md)