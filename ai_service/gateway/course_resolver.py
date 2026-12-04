import asyncio
import json

from ai_service.llm.tool_executor import execute_tool


async def resolve_course(reference: str) -> dict:

    reference = reference.strip()

    result = await execute_tool(
        "search_courses",
        {"query": reference}
    )

    if isinstance(result, dict):

        if "error" in result:
            raise RuntimeError(result["error"])

        result = [result]

    if not result:
        return {
            "status": "not_found",
            "course": None,
            "candidates": []
        }

    exact_matches = [
        course for course in result
        if reference.casefold() in (
            course["name"].casefold(),
            (course.get("course_code") or "").casefold()
        )
    ]

    candidates = exact_matches or result

    if len(candidates) == 1:

        course = candidates[0]

        return {
            "status": (
                "resolved" if course.get("course_code")
                else "missing_course_code"
            ),
            "course": course,
            "candidates": []
        }

    return {
        "status": "ambiguous",
        "course": None,
        "candidates": candidates
    }