import logging
from time import perf_counter
from typing import Any

from ai_service.gateway.gateway import process_request
from ai_service.agents.common.a2a_client import call_agent
from ai_service.agents.common.schemas import AgentRequest

from ai_service.orchestration.planner import create_plan
from ai_service.orchestration.executor import execute_plan
from ai_service.orchestration.synthesizer import synthesize_response


logger = logging.getLogger("uvicorn.error")


def requires_planning(gateway_result: dict[str, Any]) -> bool:

    return (
        gateway_result["requires_planning"]
        or len(gateway_result["courses"]) > 1
    )


async def orchestrate_request(
    question: str,
    active_course: str | None = None,
    student_context: dict[str, Any] | None = None
) -> dict[str, Any]:

    total_start = perf_counter()
    context = dict(student_context or {})

    start = perf_counter()

    gateway_result = await process_request(
        question=question,
        active_course=active_course,
        conversation_history=context.get("conversation_history", [])
    )

    logger.info("MISA | Gateway: %.2fs", perf_counter() - start)

    intent = gateway_result["intent"]
    route = gateway_result["route"]
    courses = gateway_result["courses"]
    academic_year = gateway_result["academic_year"]
    clarification = gateway_result["clarification"]

    if academic_year:
        context["academic_year"] = academic_year

    if clarification:
        answer = clarification

    elif intent == "general":
        answer = (
            "Hi! I'm MISA — Metropolia Intelligent Senior Assistant. "
            "I'm here to help you understand your courses, "
            "prepare for your studies, and make better academic decisions. "
            "What would you like to explore today?"
        )

    elif intent == "out_of_scope":
        answer = (
            "I'm mainly here to help with your studies. "
            "Feel free to ask me about courses, prerequisites "
            "or academic planning."
        )

    elif requires_planning(gateway_result):

        start = perf_counter()

        plan = await create_plan(
            question=question,
            gateway_result=gateway_result,
            student_context=context
        )

        logger.info("MISA | Planner: %.2fs", perf_counter() - start)

        start = perf_counter()

        results = await execute_plan(
            plan=plan,
            courses=courses,
            student_context=context
        )

        logger.info(
            "MISA | Specialist execution: %.2fs",
            perf_counter() - start
        )

        start = perf_counter()

        answer = await synthesize_response(
            question=question,
            results=results,
            student_context=context
        )

        logger.info("MISA | Synthesis: %.2fs", perf_counter() - start)

        if len(plan.steps) > 1:
            route = "multi_agent"
        else:
            route = plan.steps[0].agent_id

    else:

        request = AgentRequest(
            question=question,
            courses=courses,
            student_context=context
        )

        start = perf_counter()

        answer = await call_agent(
            agent_id=route,
            request=request
        )

        logger.info(
            "MISA | %s: %.2fs",
            route,
            perf_counter() - start
        )

    logger.info(
        "MISA | Total: %.2fs | Intent: %s | Route: %s",
        perf_counter() - total_start,
        intent,
        route
    )

    return {
        "answer": answer,
        "intent": intent,
        "route": route,
        "courses": courses,
        "academic_year": academic_year
    }