from a2a.types import (
    AgentCard,
    AgentCapabilities,
    AgentInterface,
    AgentSkill
)

from ai_service.agents.common.agent_registry import get_agent


config = get_agent("course_agent")


course_skill = AgentSkill(
    id="course_guidance",
    name="Academic Course Guidance",
    description=(
        "Provides course information, credits, prerequisites, "
        "learning objectives, assessment and curriculum guidance."
    ),
    tags=[
        "academic",
        "courses",
        "curriculum",
        "prerequisites"
    ],
    input_modes=["text/plain"],
    output_modes=["text/plain"]
)


course_agent_card = AgentCard(
    name=config.name,
    description=(
        "MISA specialist responsible for academic course "
        "information and curriculum guidance."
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
    skills=[course_skill]
)