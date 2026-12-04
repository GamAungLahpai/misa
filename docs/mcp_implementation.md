
# MISA — MCP Implementation

## 1. Overview

MISA uses the Model Context Protocol (MCP) to provide
standardized access to academic information, feedback
statistics and semantic retrieval tools.

MCP separates tool execution from LLM reasoning,
allowing AI components to access shared functionality
independently of their underlying model or agent framework.

## 2. Architecture

```mermaid
flowchart TD
    A[AI Gateway and Specialist Agents]
    A --> B[Tool Executor]
    B --> C[MCP Client]
    C <--> D[MCP Server]

    D --> E[Academic Tools]
    D --> F[Feedback Tools]
    D --> G[RAG Retrieval]

    E --> H[Flask REST API]
    F --> H
    H --> I[(SQLite)]

    G --> J[(ChromaDB)]
```

The MCP server exposes existing Python functions without
duplicating application or retrieval logic.

Flask remains responsible for structured data management,
while ChromaDB provides textual knowledge retrieval.

## 3. Project Structure

```text
ai_service/
├── mcp/
│   ├── __init__.py
│   ├── server.py
│   └── client.py
├── llm/
│   ├── groq_client.py
│   ├── tool_adapter.py
│   └── tool_executor.py
├── tools/
│   ├── academic_tools.py
│   ├── feedback_tools.py
│   └── flask_client.py
└── rag/
    └── retriever.py
```

## 4. MCP Server

The server is implemented using FastMCP from the official
MCP Python SDK v1.

| Property | Configuration |
|---|---|
| Server name | MISA Academic Tools |
| Host | 127.0.0.1 |
| Port | 8001 |
| Endpoint | /mcp |
| Transport | Streamable HTTP |
| Response format | JSON |

The server exposes read-only academic and retrieval tools.
MCP input schemas are generated from Python function
parameters and type annotations.

Stateless HTTP is the selected transport configuration
because the tools do not depend on persistent MCP sessions.

Conversation state is managed independently by Flask
and SQLite.

## 5. Registered Tools

The MCP server exposes 13 tools across three categories.

### Academic Tools

| Tool | Responsibility |
|---|---|
| get_all_courses | List available courses |
| search_courses | Search by course name or code |
| get_course_details | Retrieve course metadata |
| get_course_implementations | Retrieve course offerings |
| get_course_relationships | Retrieve prerequisites and dependencies |
| get_all_curriculums | List available curricula |
| get_curriculum_details | Retrieve curriculum metadata |
| get_curriculum_structure | Retrieve curriculum sections and courses |

### Feedback Tools

| Tool | Responsibility |
|---|---|
| get_feedback_summary | Retrieve aggregated feedback statistics |
| get_rating_distribution | Retrieve rating distribution |

### RAG Tools

| Tool | Responsibility |
|---|---|
| retrieve_course_knowledge | Retrieve relevant approved academic documents |
| retrieve_feedback | Perform semantic feedback retrieval |
| retrieve_all_feedback | Retrieve all synthetic feedback for a course |

Academic knowledge retrieval remains limited until
authorized documents are indexed.

## 6. MCP Client

The asynchronous MCP client manages communication
with the MCP server.

| Function | Responsibility |
|---|---|
| connect_mcp() | Establish and initialize a client connection |
| list_tools() | Discover available tools and schemas |
| call_tool() | Execute a tool with supplied arguments |

The server endpoint is configured through the
MCP_SERVER_URL environment variable.

## 7. LLM Tool Integration

The tool adapter converts MCP tool definitions into
Groq-compatible function schemas.

The tool executor manages tool invocation, response
normalization and the LLM tool-calling loop.

```mermaid
sequenceDiagram
    participant L as LLM
    participant E as Tool Executor
    participant C as MCP Client
    participant S as MCP Server
    participant T as Python Tool

    L->>E: Tool call request
    E->>C: Tool name and arguments
    C->>S: MCP tool call
    S->>T: Execute function
    T-->>S: Retrieved information
    S-->>C: MCP result
    C-->>E: Tool result
    E-->>L: Normalized JSON data
```

The application validates requested tool names and
controls execution limits.

The LLM does not directly access databases or execute
arbitrary Python functions.

## 8. Service Configuration

| Service | Port | Responsibility |
|---|---:|---|
| Flask | 5000 | Application logic and SQLite |
| FastAPI | 8000 | AI processing and orchestration |
| MCP | 8001 | Standardized tool access |

## 9. Design Decisions

- Reuse existing Python functions as MCP tools.
- Separate tool execution from LLM reasoning.
- Use asynchronous Streamable HTTP communication.
- Keep MCP independent of agent frameworks.
- Preserve deterministic database operations.
- Maintain conversation state outside MCP.
- Restrict the MCP server to internal access.

The architecture allows additional AI applications
to reuse MISA's academic tools without directly
accessing its underlying databases.

## 10. Current Limitations

- MCP is configured for local development.
- Authentication and authorization are not yet implemented.
- Session and connection reuse can be optimized.
- Academic knowledge indexing requires source authorization.
- Student feedback currently consists of synthetic data.

Production deployment requires additional security,
access control and monitoring.
