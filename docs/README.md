# MISA — Technical Documentation

This documentation describes the architecture, implementation,
interfaces, and design decisions of the Metropolia Intelligent
Senior Assistant (MISA).

For the project introduction and motivation, see the [main README](../README.md).

## Documentation Index

### System Architecture and Requirements

| Document | Description |
|---|---|
| [MVP Scope](mvp_doc.md) | Functional requirements, dataset scope, and project boundaries |
| [System Design](system_design.md) | Overall architecture, service boundaries, and technology decisions |
| [Database Design](erd.md) | Relational database schema, entity relationships, and constraints |

### Frontend

| Document | Description |
|---|---|
| [Frontend Implementation](frontend_implementation.md) | React architecture, conversation interface, state management, and API integration |

### Application Backend

| Document | Description |
|---|---|
| [Backend Implementation](backend_implementation.md) | Flask services, structured data management, and REST APIs |
| [Chat API and Memory](chat_memory_implementation.md) | Flask–FastAPI integration, conversation persistence, and contextual memory |

### AI Infrastructure

| Document | Description |
|---|---|
| [RAG Implementation](rag_implementation.md) | Document ingestion, embeddings, vector indexing, and retrieval |
| [MCP Implementation](mcp_implementation.md) | Standardized academic tools and protocol integration |
| [LLM Implementation](llm_implementation.md) | Model configuration, structured inference, and tool calling |

### Agent Architecture

| Document | Description |
|---|---|
| [AI Gateway](gateway_implementation.md) | Intent classification, course resolution, and complexity evaluation |
| [A2A Implementation](a2a_implementation.md) | Specialist services and Agent-to-Agent communication |
| [Agent Orchestration](orchestration_implementation.md) | Hybrid routing, structured planning, concurrent execution, and response synthesis |

## Operational Guides

| Document | Description |
|---|---|
| [Setup Guide](setup_guide.md) | First-time installation, environment configuration, data ingestion, and database initialization |
| [Running Guide](running_guide.md) | Application startup, functional verification, service monitoring, and troubleshooting |

## Demonstration Dataset

The [Demo Dataset](../demo_data/README.md) represents a fictional
academic institution and contains no private Metropolia academic
materials or actual student feedback.

The Setup Guide describes the data initialization and ingestion
procedures, including current compatibility limitations.

## Recommended Reading Order

```mermaid
flowchart LR
    A[MVP Scope] --> B[System Design]

    B --> C[Database Design]
    B --> D[Application Backend]
    B --> E[AI Infrastructure]

    C --> D
    D --> F[Chat API and Memory]

    E --> G[RAG]
    E --> H[MCP]
    E --> I[LLM Integration]

    G --> J[AI Gateway]
    H --> J
    I --> J

    J --> K[A2A Specialists]
    K --> L[Agent Orchestration]
    L --> F

    F --> M[Frontend]
```

## Documentation Scope

The documentation describes an independent academic AI prototype.

The system uses synthetic student feedback. Institutional integration,
authorized academic knowledge ingestion, and production deployment
require additional permissions and safeguards.

Private academic datasets, environment secrets, generated databases,
and conversation histories must remain outside public version control.

Local verification results demonstrate selected functional scenarios
rather than comprehensive production readiness.