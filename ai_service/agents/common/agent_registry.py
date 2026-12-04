from dataclasses import dataclass


@dataclass(frozen=True)
class AgentConfig:

    agent_id: str
    name: str
    port: int
    host: str = "127.0.0.1"

    @property
    def url(self) -> str:
        return f"http://{self.host}:{self.port}/"

    @property
    def card_url(self) -> str:
        return f"{self.url}.well-known/agent-card.json"


AGENT_REGISTRY = {
    "course_agent": AgentConfig(
        agent_id="course_agent",
        name="MISA Course Agent",
        port=8002
    ),
    "feedback_agent": AgentConfig(
        agent_id="feedback_agent",
        name="MISA Feedback Agent",
        port=8003
    ),
    "study_advisor_agent": AgentConfig(
        agent_id="study_advisor_agent",
        name="MISA Study Advisor Agent",
        port=8004
    )
}


def get_agent(agent_id: str) -> AgentConfig:

    if agent_id not in AGENT_REGISTRY:
        raise ValueError(f"Unknown agent: {agent_id}")

    return AGENT_REGISTRY[agent_id]


def get_all_agents() -> list[AgentConfig]:

    return list(AGENT_REGISTRY.values())