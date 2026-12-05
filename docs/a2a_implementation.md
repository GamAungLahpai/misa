# MISA — Agent-to-Agent Architecture

[Documentation Index](README.md)

## Overview

MISA exposes its three academic specialists as independent services using the Agent-to-Agent (A2A) protocol.

A2A provides an interoperable communication boundary between the orchestrator and specialist implementations.

## Architecture

```mermaid
flowchart LR
    O[Orchestrator] --> C[Shared A2A Client]
    R[Agent Registry] --> C

    C <-->|JSON-RPC| CA[Course Agent]
    C <-->|JSON-RPC| FA[Feedback Agent]
    C <-->|JSON-RPC| SA[Study Advisor]

    CA --> M[MCP Tools]
    FA --> M
    SA --> M

    CA --> L[Shared LLM Layer]
    FA --> L
    SA --> L
```

A2A handles specialist communication, while MCP handles access to tools and data.

## Module Structure

```text
ai_service/agents/
├── common/
│   ├── a2a_client.py
│   ├── agent_registry.py
│   ├── executor.py
│   ├── schemas.py
│   └── server_factory.py
└── specialists/
    ├── course/
    │   ├── agent.py
    │   ├── card.py
    │   └── server.py
    ├── feedback/
    │   ├── agent.py
    │   ├── card.py
    │   └── server.py
    └── study_advisor/
        ├── agent.py
        ├── card.py
        └── server.py
```

Each specialist package separates domain logic, capability declaration, and server integration.

## Shared Infrastructure

| Component | Responsibility |
|---|---|
| `server_factory.py` | Construct Starlette-based A2A applications |
| `executor.py` | Validate requests and invoke specialist handlers |
| `schemas.py` | Define the shared request contract |
| `agent_registry.py` | Resolve registered agent configurations |
| `a2a_client.py` | Discover Agent Cards, send requests, and extract responses |

## Specialist Registry

| Agent Identifier | Port | Advertised Skill |
|---|---:|---|
| `course_agent` | 8002 | `course_guidance` |
| `feedback_agent` | 8003 | `course_feedback` |
| `study_advisor_agent` | 8004 | `study_guidance` |

All specialists use local JSON-RPC interfaces, protocol version `1.0`, and `text/plain` input and output.

Agent Cards are exposed through:

```text
/.well-known/agent-card.json
```

## Specialist Responsibilities

| Agent | Default Model | Behaviour |
|---|---|---|
| Course Agent | GPT-OSS 20B | Uses an academic tool allowlist for course and curriculum information |
| Feedback Agent | GPT-OSS 120B | Retrieves numerical statistics and complete synthetic feedback for one course |
| Study Advisor | GPT-OSS 120B | Uses the broader MCP tool set for personalized academic guidance |

All three specialists accept optional student context.

Model inference, tool caching, and rate-limit fallback are handled by the shared [LLM layer](llm_implementation.md).

## Request Contract

The shared `AgentRequest` schema contains:

| Field | Purpose |
|---|---|
| `question` | Specialist task or student question |
| `courses` | Validated course records |
| `student_context` | Academic context and recent conversation history |

The question is transmitted as an A2A text message. Validated courses and student context are transmitted as request metadata.

## Communication Workflow

```mermaid
sequenceDiagram
    participant C as A2A Client
    participant R as Registry
    participant S as Specialist Server
    participant E as Shared Executor
    participant A as Specialist Logic

    C->>R: Resolve agent identifier
    R-->>C: Agent endpoint

    C->>S: Discover Agent Card
    S-->>C: Capabilities

    C->>S: Message and metadata
    S->>E: Request context
    E->>E: Validate AgentRequest
    E->>A: Invoke handler
    A-->>E: Generated answer
    E-->>S: Enqueue text message
    S-->>C: A2A response
```

## Design Patterns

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

    AgentExecutor <|-- MisaAgentExecutor
    MisaAgentExecutor --> AgentRequest : validates
    MisaAgentExecutor ..> SpecialistHandler : delegates
    AgentRegistry --> AgentConfig : stores
    A2AClient --> AgentRegistry : resolves
    ServerFactory ..> MisaAgentExecutor : constructs service
```

| Pattern | Application |
|---|---|
| Factory | Shared server construction |
| Strategy | Interchangeable specialist handlers |
| Adapter | Translate A2A requests into domain function calls |
| Registry | Centralize agent identities and endpoints |
| Facade | Encapsulate remote agent communication |

## Limitations

- Agent discovery uses a static registry.
- Requests are non-streaming and use a 120-second client timeout.
- Frontend progressive response rendering is not native A2A streaming.
- Each service maintains an in-memory A2A task store.
- Persistent tasks and task cancellation are not supported.
- Specialists do not independently delegate to one another.
- A2A introduces additional service and network overhead compared with direct Python calls.
- External agent integration requires additional authentication and access controls.

## Related Documentation

- [MCP Implementation](mcp_implementation.md)
- [Agent Orchestration](orchestration_implementation.md)
- [LLM Implementation](llm_implementation.md)
- [Chat API and Memory](chat_memory_implementation.md)