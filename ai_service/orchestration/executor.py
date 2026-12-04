import asyncio

from typing import Any

from pydantic import BaseModel

from ai_service.agents.common.a2a_client import call_agent
from ai_service.agents.common.schemas import AgentRequest
from ai_service.orchestration.planner import ExecutionPlan, PlanStep


class AgentResult(BaseModel):

    agent_id: str
    question: str
    answer: str | None = None
    success: bool
    error: str | None = None


async def execute_step(
    step: PlanStep,
    courses: list[dict[str, Any]],
    student_context: dict[str, Any]
) -> AgentResult:

    try:
        request = AgentRequest(
            question=step.question,
            courses=courses,
            student_context=student_context
        )

        answer = await call_agent(
            agent_id=step.agent_id,
            request=request
        )

        return AgentResult(
            agent_id=step.agent_id,
            question=step.question,
            answer=answer,
            success=True
        )

    except Exception as error:

        return AgentResult(
            agent_id=step.agent_id,
            question=step.question,
            success=False,
            error=str(error)
        )


async def execute_plan(
    plan: ExecutionPlan,
    courses: list[dict[str, Any]],
    student_context: dict[str, Any] | None = None
) -> list[AgentResult]:

    context = student_context or {}

    tasks = [
        execute_step(
            step=step,
            courses=courses,
            student_context=context
        )
        for step in plan.steps
    ]

    return await asyncio.gather(*tasks)