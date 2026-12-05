from ai_service.gateway.classifier import classify_request
from ai_service.gateway.course_resolver import resolve_course


INTENT_ROUTES = {
    "course_info": "course_agent",
    "feedback_analysis": "feedback_agent",
    "study_advice": "study_advisor_agent",
    "academic_planning": "study_advisor_agent",
    "general": "general",
    "out_of_scope": "out_of_scope"
}


async def process_request(
    question: str,
    active_course: str | None = None,
    conversation_history: list[dict[str, str]] | None = None
) -> dict:

    classification = await classify_request(
        question=question,
        active_course=active_course,
        conversation_history=conversation_history
    )

    result = {
        "intent": classification.intent,
        "route": INTENT_ROUTES[classification.intent],
        "courses": [],
        "academic_year": classification.academic_year,
        "requires_planning": classification.requires_planning,
        "clarification": None
    }

    if classification.intent in ("general", "out_of_scope"):
        return result

    if (
        classification.intent == "feedback_analysis"
        and not classification.course_references
    ):
        result["route"] = "clarification"
        result["clarification"] = "Which course are you asking about?"
        return result

    for reference in classification.course_references:

        resolution = await resolve_course(reference)

        if resolution["status"] == "resolved":
            result["courses"].append(resolution["course"])
            continue

        result["route"] = "clarification"

        if resolution["status"] == "not_found":
            result["clarification"] = (
                f"I could not find '{reference}'. "
                "Could you provide its full name or course code?"
            )

        elif resolution["status"] == "ambiguous":
            names = [
                course["name"]
                for course in resolution["candidates"]
            ]

            result["clarification"] = (
                "Which course do you mean: "
                + ", ".join(names)
                + "?"
            )

        elif resolution["status"] == "missing_course_code":
            result["clarification"] = (
                f"'{reference}' exists, but its course code "
                "is currently unavailable."
            )

        return result

    return result