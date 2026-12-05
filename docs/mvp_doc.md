# MISA — MVP Scope

[Documentation Index](README.md)

## Objective

Demonstrate an AI-powered academic guidance system that combines structured academic information, synthetic feedback, and context-aware reasoning to support students in making academic decisions.

## Dataset Scope

| Property | Scope |
|---|---|
| Degree programme | Information Technology |
| Specialization | Machine Learning |
| Curriculum | TXL24S1 |
| Programme credits | 240 ECTS |
| Detailed course coverage | 18 course implementations |
| Synthetic feedback | 540 records |
| Feedback per implementation | 30 records |

The prototype covers a subset of the target curriculum. Detailed academic document indexing requires source authorization.

## Functional Requirements

- Natural-language academic assistance.
- Course identification and clarification.
- Course information, curriculum, and prerequisite retrieval.
- Numerical and qualitative feedback analysis.
- Personalized study preparation and career-oriented guidance.
- Persistent anonymous conversations.
- Context-aware follow-up questions.

## Technical Requirements

- Separation of application logic and AI processing.
- Structured LLM-based request classification.
- Selective specialist delegation through A2A.
- Standardized tool access through MCP.
- Semantic retrieval using ChromaDB.
- Deterministic database operations and statistical calculations.
- Conversational frontend using React.

## Success Criteria

| Requirement | Expected Behaviour |
|---|---|
| Academic retrieval | Return information supported by available data |
| Request understanding | Identify intent and relevant courses |
| Clarification | Request missing or ambiguous information |
| Agent routing | Select only relevant specialists |
| Conversational memory | Understand contextual follow-up questions |
| Personalization | Adapt guidance to relevant student context |
| Privacy | Prevent unauthorized data from entering AI processing |

## Project Boundaries

The prototype excludes live institutional integration, private student feedback, institutional authentication, LLM fine-tuning, advanced recommendation algorithms, and production-scale deployment.

The architecture is intended to support additional curricula without requiring separate AI systems for each degree programme.

## Related Documentation

- [System Design](system_design.md)
- [Database Design](erd.md)
- [Chat API and Memory](chat_memory_implementation.md)