# MISA — Model Context Protocol

[Documentation Index](README.md)

## Overview

MISA uses the Model Context Protocol (MCP) to expose reusable academic and retrieval functionality through standardized tool interfaces.

MCP separates tool execution from model reasoning and prevents specialist agents from requiring direct database access.

## Architecture

```mermaid
flowchart LR
    A[Gateway and Specialist Agents] --> E[Tool Executor]
    E --> C[MCP Client]
    C <-->|Streamable HTTP| S[MCP Server]

    S --> AT[Academic Tools]
    S --> FT[Feedback Tools]
    S --> R[RAG Retriever]

    AT --> F[Flask REST API]
    FT --> F
    F --> DB[(SQLite)]
    R --> V[(ChromaDB)]
```

## Server Configuration

| Property | Value |
|---|---|
| Implementation | FastMCP, official MCP Python SDK v1 |
| Server name | MISA Academic Tools |
| Host | `127.0.0.1` |
| Port | 8001 |
| Endpoint | `/mcp` |
| Transport | Streamable HTTP |
| Response mode | JSON |
| Session mode | Stateless HTTP |

The server wraps existing Python functions instead of duplicating application or retrieval logic.

Tool input schemas are derived from Python parameters and type annotations.

## Module Structure

```text
ai_service/
├── mcp/
│   ├── server.py
│   └── client.py
├── tools/
│   ├── academic_tools.py
│   ├── feedback_tools.py
│   └── flask_client.py
└── rag/
    └── retriever.py
```

## Registered Tools

The MCP server exposes 13 read-only tools.

| Tool | Responsibility |
|---|---|
| `get_all_courses` | List courses |
| `search_courses` | Search by name or code |
| `get_course_details` | Retrieve course metadata |
| `get_course_implementations` | Retrieve course offerings |
| `get_course_relationships` | Retrieve course dependencies |
| `get_all_curriculums` | List curricula |
| `get_curriculum_details` | Retrieve curriculum metadata |
| `get_curriculum_structure` | Retrieve curriculum structure |
| `get_feedback_summary` | Retrieve numerical feedback statistics |
| `get_rating_distribution` | Retrieve rating distribution |
| `retrieve_course_knowledge` | Retrieve eligible academic documents |
| `retrieve_feedback` | Semantic feedback retrieval |
| `retrieve_all_feedback` | Full-course synthetic feedback retrieval |

## Client Interface

| Function | Responsibility |
|---|---|
| `connect_mcp()` | Establish and initialize an asynchronous connection |
| `list_tools()` | Discover tool names and schemas |
| `call_tool()` | Execute a remote tool |

The client endpoint is configured through `MCP_SERVER_URL`.

Tool discovery and execution currently establish independent MCP client sessions.

## Tool Execution

```mermaid
sequenceDiagram
    participant E as Tool Executor
    participant C as MCP Client
    participant S as MCP Server
    participant T as Python Tool

    E->>C: Tool name and arguments
    C->>S: MCP tool request
    S->>T: Execute function
    T-->>S: Result
    S-->>C: MCP response
    C-->>E: Tool content
```

The shared LLM tool executor adapts MCP schemas to the model provider's format and normalizes returned content.

## Specialist Tool Access

| Component | Tool Access |
|---|---|
| AI Gateway | Deterministic course search |
| Course Agent | Nine academic and knowledge retrieval tools |
| Feedback Agent | Deterministic statistics and full-course feedback retrieval |
| Study Advisor | All 13 registered tools |

Specialist allowlists restrict the tools exposed to the LLM.

Successful tool results are cached within each tool-assisted inference request to avoid repeated identical MCP calls.

Caching is managed by the LLM tool executor rather than the MCP server.

See [LLM Implementation](llm_implementation.md) for the model tool-calling workflow.

## Design Decisions

- Reuse existing domain functions through standardized interfaces.
- Keep MCP independent of specialist agent implementations.
- Use stateless transport for read-only tool execution.
- Maintain conversation state outside the MCP server.
- Bind tool services to local interfaces.
- Restrict unnecessary tool exposure through specialist allowlists.

## Limitations

- MCP authentication, authorization, and production monitoring are not implemented.
- Specialist allowlists are not server-level access controls.
- Independent client sessions introduce connection overhead.
- Request-level caching does not persist across requests.
- Academic knowledge retrieval depends on authorized document indexing.

External MCP integrations require appropriate access controls and source authorization.

## Related Documentation

- [Backend Implementation](backend_implementation.md)
- [RAG Implementation](rag_implementation.md)
- [LLM Implementation](llm_implementation.md)
- [A2A Implementation](a2a_implementation.md)