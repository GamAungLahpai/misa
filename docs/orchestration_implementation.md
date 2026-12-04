# MISA — Hybrid Multi-Agent Orchestration

## 1. Overview

MISA (Metropolia Intelligent Senior Assistant) combines deterministic request routing with LLM-driven planning, concurrent specialist delegation and response synthesis.

Simple questions use one specialist through A2A. Complex academic questions can involve several independent specialist tasks. Their results are combined into a single student-facing response. Greetings, out-of-scope requests and clarification requests use direct response paths.

This is a custom, bounded Plan-and-Execute workflow built with Python, Pydantic, Groq and A2A. It is not an implementation of the LangChain Deep Agents framework. Specialists remain independent services and do not delegate directly to one another.

This document records the milestone following `gateway_implementation.md` and `a2a_implementation.md`. Their earlier references to pending Gateway-to-A2A orchestration are superseded by this implementation. The complete chat API and frontend remain pending.

## 2. Architecture

```mermaid
flowchart TD
    Q[Student question and context] --> G[Lightweight Gateway]
    G --> V[Course resolution and validation]
    V --> O[Hybrid orchestrator]
    O --> D{Execution strategy}
    D -->|General or clarification| R[Direct response]
    D -->|Simple academic request| A[Shared A2A client]
    D -->|Planning required| P[Structured agent planner]
    P --> E[Concurrent plan executor]
    E --> A
    A <--> C[Course Agent]
    A <--> F[Feedback Agent]
    A <--> S[Study Advisor Agent]
    A -->|Direct execution result| R
    A -->|Planned task results| E
    E --> SY[Response synthesizer]
    SY --> R
    C --> M[MCP tools]
    F --> M
    S --> M
    M --> B[Flask API]
    B --> DB[(SQLite)]
    M --> RAG[(ChromaDB)]
```

The Gateway uses the existing lightweight Groq model to classify requests. The specialist agents and response synthesizer use the shared LLM layer for reasoning. Flask retains ownership of SQLite. The orchestrator does not access the database directly.

## 3. Module structure

```text
ai_service/
├── gateway/
│   ├── schemas.py
│   ├── classifier.py
│   ├── course_resolver.py
│   └── gateway.py
├── orchestration/
│   ├── __init__.py
│   ├── orchestrator.py
│   ├── planner.py
│   ├── executor.py
│   └── synthesizer.py
├── prompts/
│   ├── base_prompt.py
│   ├── gateway_prompt.py
│   ├── planner_prompt.py
│   ├── course_prompt.py
│   ├── feedback_prompt.py
│   ├── study_advisor_prompt.py
│   └── synthesizer_prompt.py
└── agents/
    ├── common/
    │   ├── a2a_client.py
    │   ├── agent_registry.py
    │   ├── executor.py
    │   ├── schemas.py
    │   └── server_factory.py
    └── specialists/
        ├── course/
        ├── feedback/
        └── study_advisor/
```

| Module | Responsibility |
|---|---|
| `gateway/` | Classify intent and complexity, resolve course references and request clarification |
| `orchestrator.py` | Coordinate the direct and planned execution paths |
| `planner.py` | Produce and validate a structured execution plan |
| `orchestration/executor.py` | Delegate planned tasks concurrently through A2A |
| `synthesizer.py` | Combine successful specialist responses into one answer |
| `agents/common/executor.py` | Execute one specialist's internal behavior on its A2A server |
| `prompts/` | Shared communication policy and role-specific instructions |

The two executor modules have different responsibilities: one coordinates remote agents; the other adapts an individual specialist to the A2A protocol.

## 4. Gateway complexity evaluation

The Gateway previously selected the execution strategy primarily from intent. A compound question could be classified as `course_info` even when feedback analysis and preparation advice were also requested.

`GatewayResult` now includes a required boolean field, `requires_planning`, in addition to the existing fields:

| Field | Type |
|---|---|
| `intent` | Restricted string literal |
| `course_references` | `list[str]` |
| `academic_year` | `str` or `None` |
| `requires_planning` | `bool` |

The classifier evaluates intent and complexity within the same structured LLM call. `gateway.py` propagates the flag alongside the validated courses, suggested route and clarification.

Example classification for a combined prerequisites, difficulty and preparation question:

```json
{
  "intent": "course_info",
  "course_references": ["Neural Networks"],
  "academic_year": null,
  "requires_planning": true
}
```

The orchestrator uses the following rule:

```python
def requires_planning(gateway_result: dict[str, Any]) -> bool:
    return (
        gateway_result["requires_planning"]
        or len(gateway_result["courses"]) > 1
    )
```

The multiple-course check is a deterministic safeguard. Clarification, general and out-of-scope handling take precedence over planning. Simple study advice no longer requires planning solely because of its intent.

## 5. Agent planner

`create_plan(question, gateway_result)` uses the shared `generate_structured_response()` function and the `ExecutionPlan` Pydantic schema. The planner receives the original question, intent, suggested route, validated courses, academic year and allowed agent IDs.

```mermaid
classDiagram
    class ExecutionPlan {
        +list~PlanStep~ steps
    }
    class PlanStep {
        +AgentId agent_id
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
    PlanStep ..> AgentResult : executed as
```

The planner selects only relevant specialists:

| Agent | Responsibility |
|---|---|
| `course_agent` | Course facts, prerequisites and curriculum information |
| `feedback_agent` | Difficulty, workload and practical insights from feedback |
| `study_advisor_agent` | Preparation, study strategies and academic planning |

The plan is validated in Python after model generation. It must contain one to three nonempty tasks, each assigned to an allowed agent ID, without duplicate specialist assignments. Feedback Agent is available only when exactly one course has been resolved. Tasks are intended to be independent so they can run concurrently.

These limits bound the number of delegated calls. They do not guarantee that the model selects the best specialists or that every task is factually grounded.

## 6. Concurrent execution and response synthesis

`execute_plan()` builds an `AgentRequest` for each step using the step question, validated courses and student context. `asyncio.gather()` runs the independent A2A calls concurrently. The shared A2A client handles agent discovery and communication.

Each step returns an `AgentResult` containing the agent ID, assigned question, optional answer, success flag and optional error. Exceptions within individual steps are captured so that other successful results remain available.

`synthesize_response()` combines successful results using the shared reasoning model. It receives the original question, student context, specialist answers and the questions for which information was unavailable.

- A single successful planned task returns its answer directly without another LLM call.
- Multiple planned results are synthesized, including cases with partial failures.
- If no usable result exists, a short fallback response is returned.
- Direct single-agent routing bypasses both planning and synthesis.

The implementation supports concurrent independent tasks, not dependent task graphs, iterative replanning or autonomous specialist-to-specialist delegation.

```mermaid
sequenceDiagram
    participant U as Caller
    participant G as Gateway
    participant O as Orchestrator
    participant P as Planner
    participant E as Plan executor
    participant C as Course Agent
    participant F as Feedback Agent
    participant S as Study Advisor
    participant Y as Synthesizer
    U->>O: Question and optional context
    O->>G: Classify and resolve courses
    G-->>O: Intent, courses, route, complexity
    O->>P: Create plan
    P-->>O: Validated tasks
    O->>E: Execute plan with context
    par Course task via A2A
        E->>C: Request
        C-->>E: Course answer
    and Feedback task via A2A
        E->>F: Request
        F-->>E: Feedback insights
    and Study guidance via A2A
        E->>S: Request
        S-->>E: Preparation advice
    end
    E-->>O: Structured agent results
    O->>Y: Original question and results
    Y-->>O: Combined response
    O-->>U: Answer and routing metadata
```

This sequence illustrates a three-specialist plan; actual plans may select fewer agents.

## 7. Orchestrator interface

```python
async def orchestrate_request(
    question: str,
    active_course: str | None = None,
    student_context: dict[str, Any] | None = None
) -> dict[str, Any]:
    ...
```

The returned dictionary contains `answer`, `intent`, `route`, `courses` and `academic_year`. A plan with more than one selected specialist is labeled `multi_agent`; a one-step plan uses that specialist's ID. This is execution-route metadata, not proof that all selected specialists succeeded.

The active course can be supplied by a caller. Academic year is forwarded through the student context where available. Loading and saving conversation context from Flask is not yet integrated.

Only the final answer is intended for ordinary student-facing display. Routing metadata, course resolution details and execution diagnostics are intended for application logic and development, not as part of the chat response.

## 8. Shared personality and grounding

`MISA_BASE_PROMPT` defines common instructions for the Course, Feedback, Study Advisor and Synthesizer prompts through string composition. The Gateway and Planner retain separate internal prompts because they produce structured decisions rather than student-facing responses.

The intended style is natural, concise, practical and supportive, with minimal unnecessary formatting or course identifiers. Course requirements should be distinguished from recommendations; unsupported statistics and enrollment claims should not be invented.

Feedback is a supporting knowledge source, not a feature that needs to be repeatedly advertised in conversation. For ordinary study guidance, convert simulated feedback observations into practical recommendations without narrating the retrieval or synthesis process. Do not present simulated observations as genuine student experiences. If the student specifically asks about the feedback source or statistics, disclose that the data is simulated. A persistent frontend demo notice is planned and must be implemented before public demonstration.

```mermaid
flowchart TD
    B[Shared MISA base prompt] --> C[Course prompt]
    B --> F[Feedback prompt]
    B --> S[Study Advisor prompt]
    B --> Y[Synthesizer prompt]
```

Prompt rules are not enforcement guarantees. The latest local output still included unsolicited simulated ratings and workload figures, long advice and an unsupported interpretation of prerequisite eligibility. Further prompt and evidence-grounding checks are required.

## 9. Design patterns

| Pattern or principle | Application |
|---|---|
| Mediator | Orchestrator coordinates independent components |
| Router | Gateway intent and complexity determine execution strategy |
| Plan-and-Execute | Structured planning is separated from task execution |
| Scatter-Gather | Independent specialist tasks run concurrently and their results are collected |
| Aggregator | Synthesizer combines the available answers |
| Facade | Shared A2A client hides protocol details from orchestration |
| Single Responsibility | Classification, planning, execution and synthesis are separate modules |
| DRY / composition | Shared personality and grounding rules are maintained in one prompt |

These complement the Factory, Strategy, Adapter and Registry patterns described in `a2a_implementation.md`.

## 10. Local verification

Run Flask, MCP and the three specialist servers in separate terminals with the project virtual environment active:

```bash
python -m backend.app
python -m ai_service.mcp.server
python -m ai_service.agents.specialists.course.server
python -m ai_service.agents.specialists.feedback.server
python -m ai_service.agents.specialists.study_advisor.server
```

Then run this smoke test from the project root:

```bash
python -c '
import asyncio
from ai_service.orchestration.orchestrator import orchestrate_request

async def main():
    questions = [
        "How many credits is Neural Networks?",
        "How difficult is Neural Networks?",
        "How should I prepare for Neural Networks?",
        "What are the prerequisites for Neural Networks, how difficult is it, and how should I prepare?"
    ]
    for question in questions:
        result = await orchestrate_request(question)
        print("\nQuestion:", question)
        print("Intent:", result["intent"])
        print("Route:", result["route"])
        print("Answer:", result["answer"])

asyncio.run(main())
'
```

Observed local results after the complexity update:

| Test | Classified intent | Route | Routing result |
|---|---|---|---|
| Course credits | `course_info` | `course_agent` | Passed; returned 5 credits |
| Course difficulty | `feedback_analysis` | `feedback_agent` | Passed |
| Course preparation | `study_advice` | `study_advisor_agent` | Passed |
| Combined question | `course_info` | `multi_agent` | Passed |

A separate planner/executor/synthesizer smoke test produced a three-specialist plan and a combined answer. The classifier test independently returned `false` for the first three questions and `true` for the combined question.

These are observed manual smoke tests, not comprehensive automated tests. Correct routes do not establish factual accuracy, consistent model behavior, performance or production readiness. No measured latency or token savings are claimed.

## 11. Limitations and next steps

- LLM classification and planning can vary between runs. Independent complexity evaluation improved the tested routing cases but does not guarantee future decisions.
- Multi-course feedback is not delegated to the single-course Feedback Agent. Broader comparisons require appropriate advisor logic or future per-course task support.
- Direct dispatch, planning and synthesis still need systematic failure handling and regression tests; concurrency can encounter provider rate limits.
- Verify course-specific claims against authoritative data. Keep unauthorized academic content out of external LLM requests and public repositories.
- Improve response conciseness, simulated-data handling and prerequisite grounding. The shared prompt policy is implemented but not fully satisfied in observed outputs.
- Integrate Flask conversation history and structured session context, then the FastAPI chat endpoint and Flask-to-FastAPI chat workflow.
- Add local service startup automation, the React frontend, a persistent prototype notice and final end-to-end testing.

The hybrid orchestration milestone is locally exercised. Conversation persistence integration and the complete user-facing application are not yet finished.
