# MISA — A2A Multi-Agent Architecture

## 1. Overview

MISA (Metropolia Intelligent Senior Assistant) separates academic reasoning into three specialist agents: Course Agent, Feedback Agent and Study Advisor Agent. Each specialist is now exposed as an independent local service using the Agent-to-Agent (A2A) protocol.

The A2A layer wraps the existing specialist logic rather than replacing it. All specialists continue to use the shared Groq, MCP and retrieval infrastructure.

A2A is an architectural choice for this proof of concept, demonstrating interoperable agent interfaces and separation between the future orchestrator and specialist implementations. Direct Python calls would be simpler for a single-process MVP; A2A introduces service boundaries and additional operational overhead.

## 2. Architecture

```mermaid
flowchart TD
    U[Student] -.-> API[FastAPI chat endpoint]
    API -.-> G[Lightweight Gateway]
    G -.-> O[Orchestrator]
    O -.-> C[Shared A2A client]
    REG[Agent Registry] --> C
    C <-->|A2A JSON-RPC| CA[Course Agent 8002]
    C <-->|A2A JSON-RPC| FA[Feedback Agent 8003]
    C <-->|A2A JSON-RPC| SA[Study Advisor Agent 8004]
    CA --> L[Shared Groq / LLM layer]
    FA --> L
    SA --> L
    CA --> M[MCP tools]
    FA --> M
    SA --> M
    L <--> M
    M --> F[Flask REST API 5000]
    F --> DB[(SQLite)]
    M --> R[(ChromaDB)]
```

Solid A2A links represent locally exercised specialist interfaces. Dashed links represent pending chat and orchestration integration. The FastAPI service already exists, but its complete chat workflow is not yet connected.

## 3. Folder structure

All specialist agents and shared A2A infrastructure are contained within `ai_service/agents/`.

```text
ai_service/
├── agents/
│   ├── __init__.py
│   ├── common/
│   │   ├── __init__.py
│   │   ├── a2a_client.py
│   │   ├── agent_registry.py
│   │   ├── executor.py
│   │   ├── schemas.py
│   │   └── server_factory.py
│   └── specialists/
│       ├── __init__.py
│       ├── course/
│       │   ├── __init__.py
│       │   ├── agent.py
│       │   ├── card.py
│       │   └── server.py
│       ├── feedback/
│       │   ├── __init__.py
│       │   ├── agent.py
│       │   ├── card.py
│       │   └── server.py
│       └── study_advisor/
│           ├── __init__.py
│           ├── agent.py
│           ├── card.py
│           └── server.py
├── gateway/
├── llm/
├── mcp/
├── orchestration/
├── prompts/
├── rag/
├── tools/
├── config.py
└── main.py
```

The former flat specialist modules were moved into their corresponding packages. Shared A2A files were moved from the standalone `a2a/` directory into `agents/common/`. Gateway, LLM and orchestration remain independent packages.

## 4. Shared A2A infrastructure

| Module | Responsibility |
|---|---|
| `server_factory.py` | Build a Starlette A2A application from an Agent Card and executor, using a default request handler and in-memory task store |
| `executor.py` | Reusable `MisaAgentExecutor` that validates incoming requests, delegates to an injected async handler and enqueues the result |
| `schemas.py` | Shared Pydantic `AgentRequest` contract |
| `agent_registry.py` | Immutable agent configuration records, registered identifiers, host, port and URL lookup |
| `a2a_client.py` | Discover the remote Agent Card, create a client, send a request and extract its text response |

### Request contract

| Field | Meaning |
|---|---|
| `question` | Non-empty student question, sent as an A2A text message |
| `courses` | List of validated course records, sent as request metadata |
| `student_context` | Optional academic context dictionary, sent as request metadata |

The client uses a 120-second HTTP timeout and non-streaming requests. The current executor returns direct text messages; persistent tasks, streaming and cancellation are not implemented. The server factory provides an in-memory task store per agent service.

## 5. Specialist agents

Each specialist package has three responsibilities: `agent.py` owns domain reasoning; `card.py` declares the agent identity, capabilities, protocol interface and skill; `server.py` adapts the shared request to the domain function and exposes the A2A service.

| Agent | Domain function | Responsibility |
|---|---|---|
| Course Agent | `run_course_agent(question, courses)` | Course facts, prerequisites, credits, learning objectives and curriculum information |
| Feedback Agent | `run_feedback_agent(question, course_code)` | Numerical feedback summary, qualitative comments, difficulty and study recommendations |
| Study Advisor Agent | `run_study_advisor_agent(question, courses, student_context)` | Study preparation, academic planning and personalized guidance |

The Course Agent uses an academic tool allowlist. The Feedback Agent retrieves numerical summaries and complete course-specific synthetic feedback concurrently before synthesis; its server adapter accepts one validated course at a time. The Study Advisor can use the broader MCP tool set and does not require a specific course for general advice.

### Agent Cards and local endpoints

| Registry identifier | Port | Advertised skill |
|---|---:|---|
| `course_agent` | 8002 | `course_guidance` |
| `feedback_agent` | 8003 | `course_feedback` |
| `study_advisor_agent` | 8004 | `study_guidance` |

All specialists bind to `127.0.0.1`, advertise the JSON-RPC interface with protocol version `1.0`, support `text/plain` input/output and declare streaming disabled. Agent Cards are exposed at `/.well-known/agent-card.json` on each service. MCP remains on port 8001, Flask on 5000 and FastAPI on 8000.

## 6. Design patterns

| Pattern | Implementation in MISA | Benefit |
|---|---|---|
| Factory | `create_agent_server(agent_card, executor)` | Centralizes A2A server construction |
| Strategy | `MisaAgentExecutor(handler)` | Reuses execution workflow with interchangeable specialist behavior |
| Adapter | Specialist `handle_request(...)` functions | Translate the common A2A request into existing domain function arguments |
| Registry | `AGENT_REGISTRY`, `get_agent(...)` | Centralizes specialist identifiers and service endpoints |
| Facade | `call_agent(agent_id, request)` | Hides Agent Card discovery, transport and response parsing from callers |

```mermaid
classDiagram
    class AgentExecutor {
        <<abstract>>
        +execute()
        +cancel()
    }
    class MisaAgentExecutor {
        -handler
        +execute()
        +cancel()
    }
    class AgentRequest {
        +question
        +courses
        +student_context
    }
    class AgentConfig {
        +agent_id
        +name
        +host
        +port
        +url
        +card_url
    }
    AgentExecutor <|-- MisaAgentExecutor
    MisaAgentExecutor --> AgentRequest : validates
    MisaAgentExecutor ..> SpecialistHandler : delegates
    SpecialistHandler ..> CourseAgent
    SpecialistHandler ..> FeedbackAgent
    SpecialistHandler ..> StudyAdvisorAgent
    AgentRegistry --> AgentConfig : stores
    A2AClient --> AgentRegistry : resolves
    ServerFactory ..> AgentExecutor : accepts
    ServerFactory ..> AgentCard : accepts
```

The registry is currently static rather than an autonomous discovery system. A2A is used for agent communication, while MCP exposes tools and data access. These are complementary protocol boundaries, not replacements for each other.

## 7. Communication workflow

```mermaid
sequenceDiagram
    participant C as Shared A2A client
    participant R as Registry
    participant S as Specialist server
    participant E as Shared executor
    participant A as Specialist logic
    participant M as MCP
    C->>R: Resolve agent identifier
    R-->>C: Local endpoint
    C->>S: Discover Agent Card
    S-->>C: Identity and capabilities
    C->>S: A2A message and request metadata
    S->>E: Request context
    E->>E: Validate AgentRequest
    E->>A: Invoke specialist handler
    opt Evidence retrieval
        A->>M: Execute academic or feedback tools
        M-->>A: Retrieved evidence
    end
    Note over A: Generate response using shared LLM layer
    A-->>E: Answer text
    E-->>S: Enqueue message
    S-->>C: A2A response
```

## 8. Local development and verification

Run commands from the project root with the Python virtual environment active. Start the existing Flask and MCP services first, then each required specialist in a separate terminal:

```bash
python -m ai_service.mcp.server
python -m ai_service.agents.specialists.course.server
python -m ai_service.agents.specialists.feedback.server
python -m ai_service.agents.specialists.study_advisor.server
```

The commands are for separate terminals, not a sequential script. Use the existing Flask startup command. Verify a specialist's Agent Card:

```bash
curl http://127.0.0.1:8002/.well-known/agent-card.json
```

Observed local results:

- Course service started on port 8002 and returned HTTP 200 for its Agent Card. A browser favicon request returned 404, which is harmless for this API service. A course answer was reported from the terminal client; the full answer is not reproduced here.
- Feedback A2A call returned an answer for Neural Networks using supplied course metadata.
- Study Advisor A2A call returned preparation advice reflecting the supplied beginner mathematics level and Machine Learning Engineer career goal.

These are local smoke tests, not comprehensive automated integration tests. A successful response does not itself prove that the correct tools were selected or that every generated claim is grounded in retrieved evidence.

## 9. Current limitations and next steps

Implemented: shared A2A server factory, request schema, reusable executor, registry, client and three specialist servers. The existing domain functions remain reusable independently of the protocol.

Pending:

1. Update orchestration imports after the restructuring and integrate deterministic Gateway-to-A2A dispatch.
2. Handle missing context and multi-course requests appropriately before delegating.
3. Evaluate Deep Agent planning and multi-agent delegation only after the deterministic path is reliable.
4. Add a shared MISA personality prompt, concise response guidance and grounding checks. Current generated feedback can incorrectly imply genuine student experiences even though all feedback is synthetic; this must be corrected before public demonstration.
5. Connect conversation state and the FastAPI chat endpoint, then perform end-to-end testing.
6. Add deployment configuration, service authentication, failure handling and stronger validation if moving beyond the local proof of concept.

No production deployment, autonomous inter-agent delegation, persistent A2A task storage or complete chat workflow is claimed at this milestone. The orchestrator is intended to be the caller of specialists; the specialists do not independently discover or delegate to one another in the current implementation.
