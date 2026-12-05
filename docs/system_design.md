# MISA — System Design

[Documentation Index](README.md)

## Overview

MISA combines traditional application engineering with a modular AI architecture for contextual academic guidance.

The system follows three principles:

- Lightweight AI for request understanding.
- Deterministic software for data access and execution.
- Selective specialist reasoning for academic guidance.

## System Architecture

```mermaid
flowchart LR
    U[Client] <--> F[Flask Backend]
    F <--> DB[(SQLite)]
    F <-->|REST| API[FastAPI]

    subgraph AI[AI Processing]
        API --> O[Orchestrator]
        O <--> G[Gateway]
        O <--> P[Planner]
        O <--> A[A2A Client]
        O <--> Y[Synthesizer]
    end

    subgraph Specialists
        A <--> C[Course Agent]
        A <--> FA[Feedback Agent]
        A <--> S[Study Advisor]
    end

    G --> MCP[MCP Server]
    C --> MCP
    FA --> MCP
    S --> MCP

    MCP --> F
    MCP --> R[(ChromaDB)]

    G --> L[Groq]
    P --> L
    Y --> L
    C --> L
    FA --> L
    S --> L
```

The client communicates with Flask. Flask owns persistent application state and forwards AI requests to FastAPI.

The AI components access structured data through Flask APIs rather than directly querying SQLite.

## Service Boundaries

| Service | Port | Responsibility |
|---|---:|---|
| Flask | 5000 | Application APIs and persistence |
| FastAPI | 8000 | Chat processing and orchestration |
| MCP | 8001 | Academic and retrieval tools |
| Course Agent | 8002 | Course and curriculum guidance |
| Feedback Agent | 8003 | Feedback analysis |
| Study Advisor | 8004 | Personalized academic recommendations |

All services use local endpoints in the prototype.

The intended frontend is a React application consuming the Flask conversation API.

## AI Processing Architecture

```mermaid
flowchart LR
    Q[Question and Context] --> G[Gateway]
    G --> O{Execution Strategy}

    O -->|General or clarification| R[Direct Response]
    O -->|Simple academic request| A[Single Specialist]
    O -->|Complex request| P[Planner]

    P --> E[Concurrent Execution]
    E --> S[Response Synthesis]

    A --> R
    S --> R
```

### Request Understanding

The Gateway uses a lightweight LLM to classify intent, extract course references, and evaluate whether multi-agent planning is required.

Course references are validated against structured application data before delegation.

### Specialist Reasoning

The orchestrator uses direct A2A delegation for simple academic questions.

Complex requests use a bounded execution plan containing independent specialist tasks. Tasks execute concurrently, and their available responses are synthesized when necessary.

## Data Architecture

```mermaid
flowchart LR
    A[Academic Metadata] --> I[Ingestion]
    B[Synthetic Feedback] --> I

    I --> DB[(SQLite)]
    I --> V[(ChromaDB)]

    D[Academic Documents] --> P[Parsing and Chunking]
    P --> C[Authorization Gate]
    C -->|Approved content only| V
```

| Data Store | Content |
|---|---|
| SQLite | Curricula, courses, relationships, numerical feedback, sessions, messages |
| ChromaDB | Synthetic feedback comments, embeddings, authorized academic knowledge |

Structured queries and numerical calculations use SQLite. Semantic retrieval uses ChromaDB.

The academic knowledge collection remains empty until appropriate document authorization is established.

## Communication Protocols

| Interface | Protocol |
|---|---|
| Client to Flask | REST / JSON |
| Flask to FastAPI | REST / JSON |
| AI components to tools | MCP Streamable HTTP |
| Orchestrator to specialists | A2A JSON-RPC |
| LLM inference | Groq API |

MCP standardizes tool access. A2A standardizes specialist communication. These protocols serve complementary purposes.

## Design Decisions

| Decision | Rationale |
|---|---|
| Separate Flask and FastAPI services | Decouple application state from AI processing |
| SQLite and ChromaDB | Separate structured queries from semantic retrieval |
| Lightweight Gateway model | Limit unnecessary specialist reasoning |
| Selective agent orchestration | Avoid activating unrelated specialists |
| A2A service boundaries | Support independent specialist implementations |
| Shared MCP tools | Reuse existing data-access functionality |
| Bounded conversational memory | Control historical context size |

The distributed architecture demonstrates interoperable service boundaries but introduces more operational overhead than a single-process implementation.

## Security and Privacy Boundaries

- Flask owns relational data and conversation persistence.
- Academic tools expose read-only data operations.
- Unauthorized academic documents must not enter vector indexing or external inference.
- Feedback data is synthetic.
- Relevant conversation context is forwarded to the external model provider.
- Public deployment requires authentication, authorization, retention policies, and operational safeguards.

## Related Documentation

- [Backend Implementation](backend_implementation.md)
- [RAG Implementation](rag_implementation.md)
- [AI Gateway](gateway_implementation.md)
- [Agent Orchestration](orchestration_implementation.md)
- [Chat API and Memory](chat_memory_implementation.md)