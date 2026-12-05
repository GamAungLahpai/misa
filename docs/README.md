# MISA — Technical Documentation

This documentation describes the architecture, implementation, interfaces, and design decisions of the Metropolia Intelligent Senior Assistant (MISA).

For the project introduction and motivation, see the [main README](../README.md).

## Documentation Index

### System Architecture and Requirements

| Document | Description |
|---|---|
| [MVP Scope](mvp_doc.md) | Functional requirements, dataset scope, and project boundaries |
| [System Design](system_design.md) | Overall architecture, service boundaries, and technology decisions |
| [Database Design](erd.md) | Relational database schema, entity relationships, and constraints |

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

The following guides are reserved for environment configuration, local execution, testing, and deployment.

| Planned document | Description |
|---|---|
| `setup_guide.md` | Installation, dependencies, environment configuration, and data initialization |
| `running_guide.md` | Service startup, local execution, and application usage |
| `testing_guide.md` | API verification, integration testing, and troubleshooting |


Links will be added when the corresponding guides are published.

## Recommended Reading Order

```mermaid
flowchart TD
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
```

## Documentation Scope

The documentation describes a local academic AI prototype.

The system uses synthetic student feedback. Institutional integration, authorized academic knowledge ingestion, and production deployment require additional permissions and safeguards.

Local verification results demonstrate selected functional scenarios rather than comprehensive production readiness.