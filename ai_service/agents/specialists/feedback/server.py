import uvicorn

from ai_service.agents.common.agent_registry import get_agent
from ai_service.agents.common.executor import MisaAgentExecutor
from ai_service.agents.common.schemas import AgentRequest
from ai_service.agents.common.server_factory import create_agent_server
from ai_service.agents.specialists.feedback.agent import run_feedback_agent
from ai_service.agents.specialists.feedback.card import feedback_agent_card


config = get_agent("feedback_agent")


async def handle_request(request: AgentRequest) -> str:

    if not request.courses:
        return "Which course would you like to know about?"

    if len(request.courses) > 1:
        return "Please specify one course for feedback analysis."

    course_code = request.courses[0].get("course_code")

    if not course_code:
        return "The course code is currently unavailable."

    return await run_feedback_agent(
        question=request.question,
        course_code=course_code,
        student_context=request.student_context
    )


app = create_agent_server(
    agent_card=feedback_agent_card,
    executor=MisaAgentExecutor(handle_request)
)


if __name__ == "__main__":
    uvicorn.run(
        app,
        host=config.host,
        port=config.port
    )