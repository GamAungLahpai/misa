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

## Core Capabilities

- **Intelligent Course Exploration:** Explain course content, academic importance, prerequisites, assessment methods, and connections between courses.
- **Personalized Academic Guidance:** Adapt explanations and recommendations based on a student's academic context, existing knowledge, and interests.
- **Student Experience and Insights:** Provide practical insights into course difficulty, workload, common challenges, and study strategies using authorized and privacy-filtered feedback.
- **Career-Oriented Recommendations:** Connect academic knowledge with professional competencies, identify skill gaps, and recommend relevant learning opportunities as the system evolves.

## Design Vision

MISA is designed to be degree-programme agnostic. Rather than developing a separate AI system for each academic discipline, the project aims to create a reusable academic intelligence engine that adapts to different curricula, student backgrounds, and career objectives.

The system follows a modular, deterministic-first architecture that combines lightweight AI-based request understanding, structured data retrieval, semantic search, and selective agentic reasoning.

The independent AI service is designed to support integration with institutional applications regardless of their underlying technology stack.

Although the initial focus is on students, the architecture is intended to support future extensions for teachers and academic advisors.

## System Architecture

```mermaid
flowchart LR
    U[Student] <--> FE[React]
    FE <--> G[AI Gateway Agent]
    G <--> B[Flask Backend]
    B <--> DB[(SQLite)]
    B <--> AI[Multi-Agent System]
    AI <--> RAG[RAG]
    AI <--> T[MCP / API Tools]
    AI <--> LLM[Groq]
```

MISA uses a two-layer AI architecture:

- **Lightweight Gateway Agent:** Understands natural-language requests, identifies missing information, and routes requests to appropriate tools or AI specialists.
- **Main AI Layer:** Handles complex academic questions through specialized agents, knowledge retrieval, and LLM reasoning.

The gateway minimizes unnecessary reasoning by delegating factual operations to deterministic software components whenever possible.

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | React |
| Main Backend | Flask |
| Application Database | SQLite |
| Independent AI Service | FastAPI |
| AI Architecture | Multi-Agent System |
| LLM Inference | Groq |
| Knowledge Retrieval | RAG |
| Vector Database | ChromaDB |
| Tool Integration | MCP / REST API |

## MVP Scope

The initial prototype focuses on the Information Technology degree programme, particularly the Machine Learning specialization.

The MVP is designed to demonstrate:

- Conversational course exploration.
- Academic information retrieval.
- Course assessment and prerequisite guidance.
- Synthetic student feedback analysis.
- Personalized course preparation recommendations.
- Anonymous, context-aware conversations.
- Privacy-aware data ingestion.

Broader curriculum coverage, advanced career recommendations, institutional authentication, and live academic system integration are planned as potential future extensions.

## Data Privacy and Responsible AI

MISA is developed as an independent proof of concept. Internal academic materials and institutional datasets are not included in the public repository. All student feedback used in the MVP is synthetically generated and does not represent actual student experiences or institutional statistics.

The system is designed with a privacy-aware data ingestion pipeline that aims to remove personal identifiers, sensitive information, access credentials, and other confidential content before indexing or AI processing.

Future integration with Metropolia's academic systems and actual student feedback would require institutional authorization, validated privacy safeguards, and compliance with applicable data protection requirements.


## Documentation

- [System Design](docs/system_design.md)
- [MVP Scope](docs/mvp_doc.md)
- [Entity Relationship Diagram](docs/erd.md)

## Project Status

**Currently under development — MVP stage.**

This project is an independent proof of concept developed as part of an application for Metropolia's AI development projects. It is not an official Metropolia service.

## Long-Term Vision

MISA explores how AI can help students not only understand **what they study, but also why it matters and how it contributes to their future.**
