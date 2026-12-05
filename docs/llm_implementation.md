# MISA — LLM Integration

[Documentation Index](README.md)

## Overview

The LLM layer provides shared model inference, structured request understanding, and tool-assisted reasoning.

Model access is separated from specialist logic, application persistence, and A2A communication.

## Model Configuration

| Responsibility | Model |
|---|---|
| Gateway classification and planning | `openai/gpt-oss-20b` |
| Specialist reasoning and synthesis | `openai/gpt-oss-120b` |

Models are accessed through the asynchronous Groq Python SDK.

Model identifiers are configurable through environment variables.

## Module Structure

```text
ai_service/
├── config.py
├── llm/
│   ├── groq_client.py
│   ├── tool_adapter.py
│   └── tool_executor.py
└── prompts/
```

| Module | Responsibility |
|---|---|
| `groq_client.py` | Text inference and structured output |
| `tool_adapter.py` | Translate MCP schemas into Groq function definitions |
| `tool_executor.py` | Execute tools and manage bounded inference loops |
| `config.py` | Shared credentials and model configuration |
| `prompts/` | Shared and role-specific instructions |

## Inference Interfaces

| Function | Responsibility |
|---|---|
| `generate_completion()` | Return the completion message and optional tool calls |
| `generate_response()` | Return generated response text |
| `generate_structured_response()` | Produce JSON-schema-constrained output |
| `get_groq_tools()` | Discover and adapt MCP tool definitions |
| `execute_tool()` | Invoke an MCP tool and normalize its result |
| `run_with_tools()` | Execute bounded tool-assisted inference |

Structured outputs are validated using Pydantic before being used for application decisions.

## Tool-Calling Workflow

```mermaid
sequenceDiagram
    participant A as Specialist
    participant E as Tool Executor
    participant L as Groq
    participant M as MCP Server

    A->>E: Messages and tool allowlist
    E->>M: Discover tool schemas
    M-->>E: Tool definitions

    loop Maximum five iterations by default
        E->>L: Messages and available tools
        L-->>E: Completion or tool calls

        opt Tool calls requested
            E->>M: Execute requested tools
            M-->>E: Tool results
            Note over E: Append tool calls and results to context
        end
    end

    E-->>A: Final response
```

The executor checks MCP error status and decodes JSON serialized in text content blocks.

Specialists can restrict the tools exposed to the model through an allowlist.

The Feedback Agent uses a separate deterministic evidence collection path, retrieving summary statistics and synthetic comments concurrently before generating a response.

## Prompt Composition

```mermaid
flowchart TD
    B[Shared MISA Base Prompt] --> C[Course Prompt]
    B --> F[Feedback Prompt]
    B --> S[Study Advisor Prompt]
    B --> Y[Synthesizer Prompt]

    G[Gateway Prompt] --> GC[Structured Classification]
    P[Planner Prompt] --> PC[Structured Planning]
```

The shared base prompt defines communication style, academic grounding, contextual understanding, and feedback handling.

Gateway and Planner prompts remain separate because they produce structured internal decisions rather than student-facing answers.

## Environment Configuration

| Variable | Purpose |
|---|---|
| `GROQ_API_KEY` | Model provider credentials |
| `GROQ_GATEWAY_MODEL` | Lightweight inference model |
| `GROQ_REASONING_MODEL` | Specialist reasoning model |
| `MCP_SERVER_URL` | Remote tool endpoint |
| `FLASK_BASE_URL` | Academic application endpoint |

Credentials must remain outside public version control.

## Design Decisions

- Shared provider access reduces duplicated inference code.
- Structured outputs constrain routing and planning decisions.
- Tool adapters isolate provider-specific function schemas.
- Bounded execution limits uncontrolled inference loops.
- Numerical calculations remain outside the LLM.

## Limitations

Model output is probabilistic. Structured output validation does not guarantee factual accuracy or appropriate reasoning.

Observed responses demonstrate the need for stronger academic grounding, concise communication, and consistent synthetic-data handling.

Only authorized information may be transmitted to the external inference provider.

## Related Documentation

- [MCP Implementation](mcp_implementation.md)
- [AI Gateway](gateway_implementation.md)
- [Agent Orchestration](orchestration_implementation.md)