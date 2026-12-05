# MISA — Metropolia Intelligent Senior Assistant

Imagine a knowledgeable senior student who has successfully completed a degree programme, understands the importance of each course, recognizes the connections between academic subjects, knows how each course lays the foundation for upcoming courses, and understands how academic knowledge translates into professional skills.

Someone students can turn to for questions about courses, curricula, study strategies, and career guidance.

In Finland, where social interactions tend to be relatively reserved and spontaneous conversations are less common, building friendships and establishing meaningful connections can sometimes be challenging. This can make it particularly difficult for new students, international students, and introverted individuals to approach senior students and benefit from their academic experiences.

Not every student has the opportunity to build friendships with experienced senior students who can share practical knowledge, academic advice, and career insights.

**What if such guidance were accessible to every student?**

That is the idea behind **MISA**.

MISA is an AI-powered academic assistant designed to support Metropolia students throughout their academic journey, from enrollment to graduation.

## Background and Motivation

Metropolia already provides a well-structured academic information system containing curricula, course descriptions, learning objectives, assessment criteria, and study guidelines.

However, knowing what a course contains is not necessarily the same as understanding why it matters. Students may struggle to recognize connections between courses, understand their practical relevance, or identify learning opportunities that align with their future ambitions.

MISA aims to bridge this gap by transforming existing academic information into personalized explanations, insights, and recommendations.

Rather than replacing existing academic systems or human relationships, MISA explores how artificial intelligence can complement them and make academic knowledge more accessible, understandable, and meaningful to individual students.

## Demonstration

The following video demonstrates MISA's course exploration,
context-aware conversations, feedback analysis, personalized
academic guidance, and user interface.

https://github.com/user-attachments/assets/239344ca-af40-47d1-b71a-c8f4b94ca999

---
## Core Capabilities

- **Intelligent Course Exploration:** Explain course content, academic importance, prerequisites, and connections between courses using available academic information.
- **Personalized Academic Guidance:** Adapt explanations and recommendations based on a student's academic context, existing knowledge, and interests.
- **Student Experience and Insights:** Explore course difficulty, workload, common challenges, and study strategies through feedback analysis. The prototype uses synthetic feedback.
- **Career-Oriented Recommendations:** Connect academic knowledge with professional competencies, identify skill gaps, and recommend relevant learning opportunities.
- **Context-Aware Conversations:** Understand follow-up questions and maintain relevant academic context throughout a conversation.

## Design Vision

MISA is designed to be degree-programme agnostic. Rather than developing a separate AI system for each academic discipline, the project aims to create a reusable academic intelligence engine that adapts to different curricula, student backgrounds, and career objectives.

The system follows a modular, deterministic-first architecture that combines lightweight AI-based request understanding, structured data retrieval, semantic search, and selective agentic reasoning.

The independent AI service is designed to support integration with institutional applications regardless of their underlying technology stack.

Although the initial focus is on students, the architecture is intended to support future extensions for teachers and academic advisors.

## System Architecture

```mermaid
flowchart LR
    U[Student] <--> FE[React]
    FE <--> B[Flask Backend]
    B <--> DB[(SQLite)]

    subgraph AI[FastAPI AI Service]
        G[AI Gateway] <--> M[Multi-Agent System]
    end

    B <--> G
    M <--> RAG[RAG / ChromaDB]
    M <-->|MCP| T[Academic Tools]
    M <--> LLM[Groq]
    T <--> B
```

MISA uses a two-layer AI architecture:

- **Lightweight AI Gateway:** Understands natural-language requests, resolves academic context, identifies missing information, and determines the appropriate execution strategy.
- **Main AI Layer:** Coordinates specialized agents through the Agent-to-Agent (A2A) protocol, combining structured data retrieval, semantic search, and LLM reasoning.

Simple academic requests are delegated directly to relevant specialists, while complex questions can involve structured planning, concurrent agent execution, and response synthesis.

The system minimizes unnecessary AI reasoning by delegating structured queries and numerical calculations to deterministic software components.

Model selection is based on specialist responsibilities. Lightweight models handle classification, planning, and factual retrieval, while larger models handle more complex academic reasoning.

The inference layer supports bounded tool execution, request-level tool caching, structured-output retries, and automatic model fallback when the reasoning model reaches its rate limit.

For detailed architecture, service boundaries, and communication workflows, see [System Design](docs/system_design.md).

## Extensibility and Interoperability

MISA is designed as a reusable academic intelligence system rather than an AI feature tightly coupled to a single application.

The architecture supports extensibility through three complementary interfaces:

| Interface | Purpose |
|---|---|
| REST API | Integrate MISA's AI capabilities into other applications |
| MCP | Enable other AI systems to reuse academic tools and knowledge retrieval |
| A2A | Extend the multi-agent architecture with additional compatible specialists |

Separating application logic, AI reasoning, and tool execution enables independent development and reduces dependencies between system components.

External integrations would require appropriate authorization and access controls.

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | React, JavaScript, Vite, Tailwind CSS |
| Application Backend | Flask |
| Application Database | SQLite |
| Independent AI Service | FastAPI |
| AI Architecture | Hybrid Multi-Agent System |
| LLM Inference | Groq |
| Lightweight Model | GPT-OSS 20B |
| Reasoning Model | GPT-OSS 120B |
| Knowledge Retrieval | RAG |
| Vector Database | ChromaDB |
| Embedding Model | all-MiniLM-L6-v2 |
| Tool Integration | Model Context Protocol (MCP) |
| Agent Communication | Agent-to-Agent Protocol (A2A) |
| Data Validation | Pydantic |
| Service Communication | REST / HTTPX / JSON-RPC |

## MVP Scope

The initial prototype focuses on the Information Technology degree programme, particularly the Machine Learning specialization.

The prototype dataset includes detailed metadata for 18 course implementations and 540 synthetic student feedback records.

The MVP is designed to demonstrate:

- Conversational course exploration.
- Structured academic information retrieval.
- Curriculum and prerequisite guidance.
- Numerical and qualitative feedback analysis.
- Personalized course preparation recommendations.
- Career-oriented academic guidance.
- Anonymous, context-aware conversations.
- Selective multi-agent reasoning.
- Privacy-aware data ingestion.
- A responsive conversational interface with persistent history, appearance settings, and progressive response rendering.

Broader curriculum coverage, advanced career recommendations, institutional authentication, and live academic system integration are potential future extensions.

See [MVP Scope](docs/mvp_doc.md) for detailed requirements and project boundaries.

## Data Privacy and Responsible AI

MISA is developed as an independent proof of concept and is not an official Metropolia service.

All student feedback used in the MVP is synthetically generated and does not represent actual student experiences or institutional statistics.

Academic document indexing requires appropriate source authorization. Restricted academic materials, institutional datasets, credentials, and private conversation data must remain outside the public repository.

Relevant conversation context is transmitted to the external LLM provider during inference.

Future integration with Metropolia's academic systems and actual student feedback would require institutional authorization, validated privacy safeguards, access controls, and compliance with applicable data protection requirements.

## Getting Started

Interested in exploring MISA or running it locally?

```mermaid
flowchart LR
    A[Clone Repository] --> B[Setup Guide]
    B --> C[Running Guide]
    C --> D[Explore MISA]
```

1. Clone this repository.
2. Follow the [Setup Guide](docs/setup_guide.md) to install dependencies, configure the environment, and initialize the databases.
3. Follow the [Running Guide](docs/running_guide.md) to start and verify the application.

A [fictional demonstration dataset](demo_data/README.md) is provided separately from the private academic dataset.

The demonstration dataset contains no actual Metropolia academic materials or student feedback. Compatibility with the existing ingestion scripts requires verification before a complete fresh-install workflow can be guaranteed.

## Documentation

For detailed information about the system architecture, database design, frontend, backend, AI infrastructure, and agent implementation, see the [Technical Documentation Index](docs/README.md).

## Long-Term Vision

MISA explores how AI can help students not only understand **what they study, but also why it matters and how it contributes to their future.**
