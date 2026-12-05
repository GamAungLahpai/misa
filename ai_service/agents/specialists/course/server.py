import uvicorn

from ai_service.agents.common.agent_registry import get_agent
from ai_service.agents.common.executor import MisaAgentExecutor
from ai_service.agents.common.schemas import AgentRequest
from ai_service.agents.common.server_factory import create_agent_server
from ai_service.agents.specialists.course.agent import run_course_agent
from ai_service.agents.specialists.course.card import course_agent_card


config = get_agent("course_agent")


async def handle_request(request: AgentRequest) -> str:

    return await run_course_agent(
        question=request.question,
        courses=request.courses,
        student_context=request.student_context
    )


app = create_agent_server(
    agent_card=course_agent_card,
    executor=MisaAgentExecutor(handle_request)
)


if __name__ == "__main__":
    uvicorn.run(
        app,
        host=config.host,
        port=config.port
    )