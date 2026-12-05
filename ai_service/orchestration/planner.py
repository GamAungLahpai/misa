import json

from typing import Any, Literal

from groq.types.chat import ChatCompletionMessageParam
from pydantic import BaseModel, ConfigDict

from ai_service.llm.groq_client import generate_structured_response
from ai_service.prompts.planner_prompt import PLANNER_SYSTEM_PROMPT


AgentId = Literal[
    "course_agent",
    "feedback_agent",
    "study_advisor_agent"
]


class PlanStep(BaseModel):

    model_config = ConfigDict(extra="forbid")

    agent_id: AgentId
    question: str


class ExecutionPlan(BaseModel):

    model_config = ConfigDict(extra="forbid")

    steps: list[PlanStep]


async def create_plan(
    question: str,
    gateway_result: dict[str, Any],
    student_context: dict[str, Any] | None = None
) -> ExecutionPlan:

    courses = gateway_result["courses"]

    available_agents = [
        "course_agent",
        "study_advisor_agent"
    ]

    if len(courses) == 1:
        available_agents.append("feedback_agent")

    context = {
        "question": question,
        "intent": gateway_result["intent"],
        "suggested_route": gateway_result["route"],
        "courses": courses,
        "academic_year": gateway_result["academic_year"],
        "student_context": student_context or {},
        "available_agents": available_agents
    }

    messages: list[ChatCompletionMessageParam] = [
        {
            "role": "system",
            "content": PLANNER_SYSTEM_PROMPT
        },
        {
            "role": "user",
            "content": json.dumps(context, ensure_ascii=False)
        }
    ]

    result = await generate_structured_response(
        messages=messages,
        schema=ExecutionPlan.model_json_schema(),
        schema_name="execution_plan"
    )

    if isinstance(result, str):
        plan = ExecutionPlan.model_validate_json(result)
    else:
        plan = ExecutionPlan.model_validate(result)

    if not 1 <= len(plan.steps) <= 3:
        raise ValueError("Invalid number of planning steps")

    selected_agents = set()

    for step in plan.steps:

        if step.agent_id not in available_agents:
            raise ValueError("Unavailable agent selected")

        if step.agent_id in selected_agents:
            raise ValueError("Duplicate agent selected")

        if not step.question.strip():
            raise ValueError("Empty specialist question")

        selected_agents.add(step.agent_id)

    return plan