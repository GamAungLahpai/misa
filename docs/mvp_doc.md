# MISA — MVP Scope

## 1. Objective

Develop a functional prototype of the Metropolia Intelligent Senior Assistant (MISA) that demonstrates AI-powered academic assistance using real curriculum information and synthetic student feedback.

## 2. Dataset Scope

- Degree programme: Information Technology.
- Specialization: Machine Learning.
- Coverage: One complete curriculum.
- Course information: Real academic data.
- Student feedback: Clearly labelled synthetic data.

## 3. Core Functionalities

- Natural-language academic assistance.
- Course identification and clarification of missing information.
- Course information and prerequisite retrieval.
- Student feedback statistics and difficulty analysis.
- Qualitative feedback analysis using RAG.
- Personalized course preparation and study recommendations.

## 4. Technical Scope

- React frontend.
- Flask application backend with SQLite.
- Independent FastAPI AI service.
- Lightweight gateway agent for context validation and routing.
- Multi-agent reasoning architecture.
- Groq-hosted LLMs.
- MCP and REST API tool integration.
- RAG with ChromaDB.
- Privacy-aware data ingestion pipeline.

## 5. Out of Scope

- Integration with live Metropolia information systems.
- Actual private student feedback.
- Institutional authentication.
- Support for multiple degree programmes.
- Advanced recommendation algorithms.
- Production-scale deployment.
- LLM fine-tuning.

## 6. Success Criteria

The MVP should demonstrate:

- Accurate retrieval of academic information.
- Effective clarification of incomplete requests.
- Appropriate routing between deterministic tools and AI reasoning.
- Context-aware and grounded academic recommendations.
- Privacy-aware feedback processing.
- Reasonable response latency.
- Modular and extensible system architecture.

## 7. Data Privacy

The MVP uses authorized academic information and synthetic student feedback. Integration with actual institutional feedback requires appropriate authorization and validated privacy controls.
