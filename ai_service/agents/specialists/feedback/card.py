from a2a.types import (
    AgentCard,
    AgentCapabilities,
    AgentInterface,
    AgentSkill
)

from ai_service.agents.common.agent_registry import get_agent


config = get_agent("feedback_agent")


feedback_skill = AgentSkill(
    id="course_feedback",
    name="Academic Feedback Analysis",
    description=(
        "Analyzes course difficulty, workload, feedback, "
        "learning challenges and practical study recommendations."
    ),
    tags=[
        "academic",
        "feedback",
        "difficulty",
        "workload"
    ],
    input_modes=["text/plain"],
    output_modes=["text/plain"]
)


feedback_agent_card = AgentCard(
    name=config.name,
    description=(
        "MISA specialist responsible for course feedback "
        "analysis and practical academic insights."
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
    skills=[feedback_skill]
)