import uvicorn

from ai_service.agents.common.agent_registry import get_agent
from ai_service.agents.common.executor import MisaAgentExecutor
from ai_service.agents.common.schemas import AgentRequest
from ai_service.agents.common.server_factory import create_agent_server
from ai_service.agents.specialists.study_advisor.agent import (
    run_study_advisor_agent
)
from ai_service.agents.specialists.study_advisor.card import (
    study_advisor_agent_card
)


config = get_agent("study_advisor_agent")


async def handle_request(request: AgentRequest) -> str:

    return await run_study_advisor_agent(
        question=request.question,
        courses=request.courses,
        student_context=request.student_context
    )


app = create_agent_server(
    agent_card=study_advisor_agent_card,
    executor=MisaAgentExecutor(handle_request)
)


if __name__ == "__main__":
    uvicorn.run(
        app,
        host=config.host,
        port=config.port
    )