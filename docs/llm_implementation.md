# MISA — LLM Integration and Tool Calling

## 1. Overview

MISA (Metropolia Intelligent Senior Assistant) is an independent academic guidance proof of concept for Metropolia University of Applied Sciences. The LLM layer provides reusable model inference, structured request understanding and tool-assisted reasoning for the Gateway and specialist agents.

This layer is independent of the A2A transport and the Flask database implementation. It builds on the previously implemented MCP tools and RAG retrieval pipeline.

## 2. Model strategy

| Responsibility | Configured model |
|---|---|
| Lightweight Gateway classification | `openai/gpt-oss-20b` |
| Specialist reasoning and synthesis | `openai/gpt-oss-120b` |

Both models are accessed through Groq using the asynchronous Python SDK. Model identifiers are configurable rather than embedded in individual agents. The Gateway uses structured output to classify requests; specialists use the reasoning model for academic guidance.

```mermaid
flowchart TD
    G[Gateway] --> S[Structured completion]
    A[Specialist agents] --> T[Tool-assisted completion]
    S --> L[Shared Groq client]
    T --> L
    T <--> M[MCP client]
    M <--> MS[MCP server]
    MS --> F[Flask REST API]
    MS --> R[ChromaDB retrieval]
    L <--> P[Groq inference API]
```

## 3. Module structure

```text
ai_service/
├── config.py
├── llm/
│   ├── groq_client.py
│   ├── tool_adapter.py
│   └── tool_executor.py
├── mcp/
│   ├── client.py
│   └── server.py
└── prompts/
```

| Module | Responsibility |
|---|---|
| `groq_client.py` | Shared asynchronous Groq inference and structured output |
| `tool_adapter.py` | Convert MCP tool definitions into Groq-compatible function schemas |
| `tool_executor.py` | Execute remote MCP tools, decode results and manage the LLM tool-call loop |
| `config.py` | Centralize model identifiers, credentials and service configuration |
| `prompts/` | Organize prompt instructions separately from transport and model access |

## 4. Inference interfaces

| Function | Purpose |
|---|---|
| `generate_completion(...)` | Return the model's completion message, including any tool calls |
| `generate_response(...)` | Return plain response text |
| `generate_structured_response(messages, schema, schema_name)` | Request a strict JSON-schema response from the Gateway model |
| `get_groq_tools()` | Discover MCP tools and adapt their schemas for model tool calling |
| `execute_tool(tool_name, arguments)` | Invoke an MCP tool and normalize its result |
| `run_with_tools(...)` | Run an iterative model/tool workflow until a final answer or iteration limit |

The tool executor supports an optional allowlist so a specialist can expose only the tools relevant to its responsibility. The current tool loop has a default maximum of five iterations.

## 5. Tool-calling workflow

```mermaid
sequenceDiagram
    participant A as Specialist
    participant L as LLM layer
    participant G as Groq
    participant M as MCP server
    A->>L: Messages and allowed tools
    L->>M: Discover available tool schemas
    M-->>L: MCP tool definitions
    loop Bounded tool-call iterations
        L->>G: Messages and function schemas
        G-->>L: Completion or tool calls
        opt Tool calls requested
            L->>M: Execute tool with arguments
            M-->>L: Tool result
            Note over L: Append assistant tool calls and tool results to context
        end
    end
    L-->>A: Final answer
```

MCP results may contain JSON serialized within text content blocks. The executor checks tool error status and decodes JSON where appropriate. Database queries and numerical feedback calculations remain outside the LLM.

The Feedback Agent also uses a deterministic evidence collection path: fetch the numerical feedback summary and all relevant synthetic comments in parallel, then use the model to synthesize an answer. Semantic retrieval remains available for more targeted questions.

## 6. Design decisions

- **Separation of concerns:** model access, tool adaptation, tool execution and specialist reasoning are separate modules.
- **Adapter pattern:** MCP tool definitions are translated into the model provider's function-calling format.
- **Facade pattern:** shared inference and tool-loop functions hide provider and protocol details from specialists.
- **Deterministic execution:** validated tool calls retrieve evidence; the model interprets and explains it.
- **Bounded execution:** limit tool-call iterations to prevent unbounded reasoning loops.

## 7. Configuration and privacy

The project uses `.env` for `GROQ_API_KEY` and configurable settings. Relevant configuration names include `GROQ_GATEWAY_MODEL`, `GROQ_REASONING_MODEL`, `FLASK_BASE_URL` and `MCP_SERVER_URL`. Do not commit credentials.

All current student feedback is synthetic. Feedback summaries and comments must not be presented as real student experiences. Academic documents prepared locally but not authorized for external model processing must not be sent to Groq. The academic vector collection is not yet populated with approved knowledge.

## 8. Implementation status

Implemented and locally exercised: Groq text inference, structured Gateway output, MCP tool adaptation, remote tool execution, iterative tool calling and specialist responses. The latest A2A tests also returned answers from the specialist services.

Remaining work: standardized MISA personality, stronger grounding checks, consistent synthetic-data disclosure, better retrieval relevance, production error handling and complete chat orchestration. Model availability and performance can change; the model identifiers above describe the current project configuration, not a permanent provider guarantee.
