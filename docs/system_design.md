# MISA — System Design

## 1. System Overview

Metropolia Intelligent Senior Assistant (MISA) is an AI-powered academic assistant designed to provide course information, student feedback insights and personalized academic guidance through a natural-language conversational interface.

The system separates application logic from AI intelligence, allowing independent development, deployment and integration with existing institutional systems.

MISA follows a **lightweight AI for understanding, deterministic software for execution, and advanced AI for reasoning** design principle.

## 2. High-Level System Architecture

```mermaid
flowchart LR
    U[User] <--> FE[React Frontend]
    FE <--> A1[First AI Layer<br/>Single Gateway Agent]
    A1 <--> BE[Flask Backend]
    BE <--> A2[Main AI Layer<br/>Multi-Agent System]
    BE <--> DB[(SQLite)]
```

The gateway agent understands the student's request, checks for missing academic context and determines the appropriate execution path. Flask handles application logic and structured data access. Requests requiring deeper reasoning are forwarded to the main multi-agent system.

Both AI layers belong to the independent FastAPI AI service. The diagram represents the logical request flow rather than the physical network topology.

## 3. Technology Stack

| Component | Technology |
|---|---|
| Frontend | React |
| Main Backend | Flask |
| Application Database | SQLite |
| Independent AI Service | FastAPI |
| First AI Layer | Single Gateway Agent |
| Main AI Layer | Multi-Agent System |
| LLM Inference | Groq-hosted models |
| Knowledge Retrieval | RAG |
| Vector Store | ChromaDB |
| Tool Integration | MCP / REST API |
| Service Communication | REST API / JSON |

## 4. Two-Layer AI Architecture

The AI service consists of a lightweight gateway agent and a multi-agent reasoning layer. Both use Groq-hosted LLMs, with different model capabilities suited to their responsibilities.

```mermaid
flowchart TD
    Q[Student Request] --> G[Layer 1: Single Gateway Agent]
    G --> D{Request Evaluation}

    D -->|Missing Context| C[Ask for Clarification]
    D -->|Sufficient Context| B[Flask Backend]

    B -->|Factual Request| T[API / MCP Tools]
    B -->|Reasoning Required| O[Layer 2: Multi-Agent System]

    O --> K[Relevant Specialists, Tools and RAG]
    K --> L[LLM Reasoning]

    C --> R[Response to User]
    T --> R
    L --> R
```

### 4.1 Layer 1 — Lightweight Gateway Agent

A single agent using a fast, lightweight Groq-hosted LLM to understand free-text student requests.

Its responsibilities include:

- Identify user intent and extract relevant academic context.
- Detect missing information, such as course name, course code or academic year, when required.
- Ask clarification questions and use existing conversation context.
- Route simple requests to deterministic backend operations.
- Forward complex or ambiguous requests to the main AI layer.

Extracted information is validated against authoritative application data using deterministic logic. The gateway does not perform deep academic reasoning.

### 4.2 Layer 2 — Multi-Agent Reasoning

The main AI layer handles requests requiring interpretation, synthesis and personalized academic guidance.

| Component | Responsibility |
|---|---|
| AI Orchestrator | Coordinates specialists and execution flow |
| Course Agent | Course content, prerequisites and learning outcomes |
| Feedback Agent | Student experiences, workload and difficulty analysis |
| Study Advisor Agent | Study strategies and personalized recommendations |
| Shared Tools and RAG | Retrieve relevant academic data and knowledge |
| Groq-hosted LLM | Reasoning and response generation |

Only relevant specialists are activated. Deterministic retrieval and statistical calculations are preferred before LLM-based reasoning.

## 5. Data and Knowledge Architecture

MISA separates external academic data sources, structured application data and AI knowledge retrieval. An independent data ingestion layer allows the system to integrate multiple authorized sources without depending on a single institutional database.

```mermaid
flowchart TD
    S[Academic Systems / Feedback Platforms / Documents]
    S --> I[Data Ingestion Layer]
    I --> P[Privacy Filtering and Data Processing]

    P -->|Structured Data and Aggregated Ratings| DB
    P -->|Sanitized Text and Embeddings| VDB

    subgraph APP[Application Backend]
        DB[(SQLite)] <--> BE[Flask]
    end

    subgraph AI[FastAPI AI Service]
        VDB[(ChromaDB)] <--> RAG[RAG System]
        RAG <--> A[AI Layers]
    end

    BE <-->|API / MCP| A
```

### Data Ingestion Layer

Academic information may originate from institutional systems such as OMA / Peppi, feedback platforms such as Microsoft Forms, or academic documents and authorized file exports. The exact institutional integrations and access permissions remain to be confirmed.

For the MVP, public academic information and synthetic feedback can be imported from CSV, JSON or Excel files. The ingestion layer processes and distributes data according to its intended use.

### Application Database — SQLite

SQLite is owned by Flask and serves as the authoritative source of structured data within MISA.

Potential contents include:

- Courses, curricula, credits, prerequisites and academic years.
- Learning outcomes and assessment criteria.
- Privacy-safe aggregated feedback statistics, such as difficulty, workload and ratings.
- Conversation context.

Original feedback records can remain in their authorized source systems and do not need to be duplicated in SQLite.

The AI service accesses structured data through controlled APIs or MCP tools rather than directly accessing SQLite.

### AI Knowledge Store — RAG

RAG and ChromaDB are owned by the independent AI service.

The vector store contains sanitized qualitative feedback, course descriptions, academic documents and other relevant textual knowledge, together with their embeddings and metadata.

Retrieval can be filtered by course ID, academic year and document type.

The vector store contains derived knowledge rather than replacing the original data sources.

### Feedback Privacy Filtering

Before feedback is stored or indexed in MISA, the ingestion layer removes or redacts personal identifiers, sensitive information and potentially identifying details.

Feedback that cannot be safely anonymized is excluded from AI retrieval. Aggregated statistics must also avoid exposing identifiable individuals.

Only authorized, privacy-filtered feedback is made available to AI components.

The MVP uses public academic information and clearly identified synthetic feedback. Production use of institutional feedback requires authorization and validation of the privacy controls.
