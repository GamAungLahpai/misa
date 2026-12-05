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
    U[Student] <--> FE[React Frontend]
    FE <--> F[Flask Backend]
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

The React frontend communicates with Flask through REST APIs.

Flask owns persistent application state and forwards AI requests to FastAPI.

AI components access structured data through Flask APIs rather than directly querying SQLite.

## Service Boundaries

| Service | Port | Responsibility |
|---|---:|---|
| React | 5173 | Conversational user interface |
| Flask | 5000 | Application APIs and persistence |
| FastAPI | 8000 | Chat processing and orchestration |
| MCP | 8001 | Academic and retrieval tools |
| Course Agent | 8002 | Course and curriculum guidance |
| Feedback Agent | 8003 | Feedback analysis |
| Study Advisor | 8004 | Personalized academic recommendations |

All application services use local endpoints in the prototype.

SQLite and ChromaDB operate as persistent embedded databases without separate database server processes.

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

The Gateway uses a lightweight LLM to classify intent, extract course references, and evaluate whether structured planning is required.

Course references are validated against structured application data before delegation.

### Specialist Reasoning

The orchestrator uses direct A2A delegation for simple academic questions.

Complex requests use bounded execution plans containing independent specialist tasks. Tasks execute concurrently, and their available responses are synthesized when necessary.

### Model Selection and Reliability

| Component | Default Model |
|---|---|
| Gateway and Planner | GPT-OSS 20B |
| Course Agent | GPT-OSS 20B |
| Feedback Agent | GPT-OSS 120B |
| Study Advisor | GPT-OSS 120B |
| Synthesizer | GPT-OSS 120B |

The shared LLM layer supports:

- Rate-limit fallback for ordinary completions.
- Corrective structured-output retries.
- Request-level tool result caching.
- Bounded tool-assisted inference.

See [LLM Implementation](llm_implementation.md) for implementation details.

## Data Architecture

```mermaid
flowchart LR
    A[Academic Metadata] --> I[Ingestion]
    B[Synthetic Feedback] --> I

    I --> DB[(SQLite)]
    I --> V[(ChromaDB)]

    D[Academic Documents] --> P[Parsing and Chunking]
    P --> C[Prepared Academic Chunks]
    C -. Authorized indexing .-> V
```

| Data Store | Content |
|---|---|
| SQLite | Curricula, courses, relationships, numerical feedback, sessions, messages |
| ChromaDB | Synthetic feedback comments, embeddings, eligible academic knowledge |
| Browser localStorage | Conversation index, titles, and appearance preferences |

Structured queries and numerical calculations use SQLite. Semantic retrieval uses ChromaDB.

The academic document pipeline currently prepares chunks locally without automatically indexing them.

The academic knowledge collection remains empty pending source authorization.

A separate fictional demonstration dataset is provided for public distribution. Its ingestion compatibility requires verification.

## Communication Protocols

| Interface | Protocol |
|---|---|
| React to Flask | REST / JSON |
| Flask to FastAPI | REST / JSON |
| AI components to tools | MCP Streamable HTTP |
| Orchestrator to specialists | A2A JSON-RPC |
| LLM inference | Groq API |

MCP standardizes tool access. A2A standardizes specialist communication. These protocols serve complementary purposes.

Current conversation responses are non-streaming. Progressive response rendering is handled by the frontend.

## Extensibility

```mermaid
flowchart LR
    FE[React Frontend] --> F[Flask]
    F --> AI[Independent AI Service]

    EXT[External Applications] -. REST API .-> AI
    EA[External AI Systems] -. MCP .-> MCP[MCP Server]

    AI --> A[A2A Specialists]
    A -. Extension .-> N[Additional Specialists]
    A --> MCP
```

The independent AI service supports architectural separation from application-specific interfaces.

REST, MCP, and A2A provide extension points for future integrations with external applications, AI systems, and additional specialists.

Dashed connections represent potential extensions rather than deployed integrations.

## Design Decisions

| Decision | Rationale |
|---|---|
| Separate Flask and FastAPI services | Decouple application state from AI processing |
| SQLite and ChromaDB | Separate structured queries from semantic retrieval |
| Responsibility-based model selection | Balance latency and reasoning requirements |
| Selective agent orchestration | Avoid activating unrelated specialists |
| A2A service boundaries | Support independent specialist implementations |
| Shared MCP tools | Reuse existing data-access functionality |
| Bounded conversational memory | Control historical context size |
| Shared inference reliability mechanisms | Reduce repeated calls and improve failure handling |

The distributed architecture demonstrates interoperable service boundaries but introduces more operational overhead than a single-process implementation.

## Security and Privacy Boundaries

- Flask owns relational data and conversation persistence.
- Academic tools expose read-only data operations.
- Unauthorized academic documents must not enter vector indexing or external inference.
- Feedback data is synthetic.
- Relevant conversation context is forwarded to the external model provider.
- Private datasets, credentials, and generated databases remain outside public version control.
- Public deployment requires authentication, authorization, retention policies, and operational safeguards.

## Related Documentation

- [Frontend Implementation](frontend_implementation.md)
- [Backend Implementation](backend_implementation.md)
- [RAG Implementation](rag_implementation.md)
- [LLM Implementation](llm_implementation.md)
- [AI Gateway](gateway_implementation.md)
- [Agent Orchestration](orchestration_implementation.md)
- [Chat API and Memory](chat_memory_implementation.md)