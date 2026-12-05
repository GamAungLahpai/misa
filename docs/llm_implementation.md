# MISA — LLM Integration

[Documentation Index](README.md)

## Overview

The LLM layer provides shared model inference, structured output,
and tool-assisted reasoning independently of specialist logic.

## Model Configuration

| Responsibility | Default Model |
|---|---|
| Gateway and Planner | `openai/gpt-oss-20b` |
| Course Agent | `openai/gpt-oss-20b` |
| Feedback Agent | `openai/gpt-oss-120b` |
| Study Advisor Agent | `openai/gpt-oss-120b` |
| Synthesizer | `openai/gpt-oss-120b` |

Models are accessed through the asynchronous Groq Python SDK
and configured through environment variables.

```mermaid
flowchart LR
    G[Gateway and Planner] --> L[GPT-OSS 20B]
    C[Course Agent] --> L

    F[Feedback Agent] --> H[GPT-OSS 120B]
    S[Study Advisor] --> H
    Y[Synthesizer] --> H

    H -. Rate Limit Fallback .-> L
```

## Module Structure

| Module | Responsibility |
|---|---|
| `llm/groq_client.py` | Inference, structured output, retry and fallback |
| `llm/tool_adapter.py` | Convert MCP schemas into Groq tool definitions |
| `llm/tool_executor.py` | Tool execution, caching and inference loops |
| `config.py` | Provider credentials and model configuration |
| `prompts/` | Shared and role-specific instructions |

## Inference Interfaces

| Function | Responsibility |
|---|---|
| `generate_completion()` | Return completion message and optional tool calls |
| `generate_response()` | Generate text responses |
| `generate_structured_response()` | Generate schema-constrained JSON |
| `get_groq_tools()` | Discover and adapt MCP tools |
| `execute_tool()` | Execute an MCP tool |
| `run_with_tools()` | Manage tool-assisted inference |

## Tool-Calling Workflow

```mermaid
flowchart TD
    A[Specialist Request] --> B[Discover MCP Tools]
    B --> C[LLM Inference]
    C --> D{Tool Calls?}

    D -->|No| R[Final Response]
    D -->|Yes| E{Cached Result?}

    E -->|Yes| F[Reuse Result]
    E -->|No| G[Execute Tool and Cache Success]

    F --> H[Update Context]
    G --> H

    H --> I{Continue?}
    I -->|Yes| C
    I -->|No| J[Final Inference Without Tools]
    J --> R
```

The executor:

- Restricts available tools through specialist allowlists.
- Supports eight inference iterations by default.
- Caches successful tool results using tool names and arguments.
- Stops when all requested tools repeat cached calls.
- Generates a final answer without tools when the loop limit is reached.

The cache is limited to the current inference request.

The Feedback Agent uses deterministic evidence collection
instead of an iterative tool-calling loop.

## Reliability

### Model Fallback

Ordinary completions automatically fall back to GPT-OSS 20B
when the reasoning model encounters a rate limit.

Fallback is attempted once per completion. Automatic SDK
retries are disabled for ordinary completions.

### Structured Output Retry

Gateway and Planner inference use strict JSON schemas.

Recognized provider-side JSON validation failures trigger
one corrective retry at temperature zero.

Pydantic validates structured results before they are used
for application decisions.

## Prompt Composition

```mermaid
flowchart LR
    B[Base Prompt] --> C[Course Prompt]
    B --> F[Feedback Prompt]
    B --> S[Study Advisor Prompt]
    B --> Y[Synthesizer Prompt]
```

Gateway and Planner prompts remain independent because they
produce structured internal decisions.

## Performance

A local comparison measured Course Agent performance
using two different models for the same question.

| Measurement | GPT-OSS 120B | GPT-OSS 20B |
|---|---:|---:|
| Specialist execution | 25.71 s | 2.72 s |
| Total orchestration | 27.13 s | 3.96 s |

The lightweight model reduced observed total latency by
approximately 85.4%.

This represents a single comparison rather than a
comprehensive benchmark.

## Limitations

- Model responses remain probabilistic.
- Fallback models may provide different reasoning quality.
- Exhausted model quotas can prevent response generation.
- Structured-output retry requires further targeted testing.
- Tool caching does not persist across requests.
- Only authorized information may be transmitted to Groq.

## Related Documentation

- [MCP Implementation](mcp_implementation.md)
- [AI Gateway](gateway_implementation.md)
- [Agent Orchestration](orchestration_implementation.md)
- [Setup Guide](setup_guide.md)