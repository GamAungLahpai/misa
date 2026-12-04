from a2a.types import (
    AgentCard,
    AgentCapabilities,
    AgentInterface,
    AgentSkill
)

from ai_service.agents.common.agent_registry import get_agent


config = get_agent("study_advisor_agent")


study_advisor_skill = AgentSkill(
    id="study_guidance",
    name="Academic Study Guidance",
    description=(
        "Provides personalized study recommendations, "
        "course preparation strategies, academic planning "
        "and career-oriented learning guidance."
    ),
    tags=[
        "academic",
        "study_planning",
        "learning",
        "career",
        "recommendations"
    ],
    input_modes=["text/plain"],
    output_modes=["text/plain"]
)


study_advisor_agent_card = AgentCard(
    name=config.name,
    description=(
        "MISA specialist responsible for academic planning, "
        "learning strategies and personalized study guidance."
    ),
    version="1.0.0",
    default_input_modes=["text/plain"],
    default_output_modes=["text/plain"],
    capabilities=AgentCapabilities(
        streaming=False
    ),
    supported_interfaces=[
        AgentInterface(
            url=config.url,
            protocol_binding="JSONRPC",
            protocol_version="1.0"
        )
    ],
    skills=[study_advisor_skill]
)