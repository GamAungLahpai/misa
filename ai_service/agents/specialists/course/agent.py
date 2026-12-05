import json

from ai_service.config import GROQ_REASONING_MODEL
from ai_service.llm.tool_executor import run_with_tools
from ai_service.prompts.course_prompt import COURSE_SYSTEM_PROMPT


COURSE_TOOLS = {
    "get_all_courses",
    "search_courses",
    "get_course_details",
    "get_course_implementations",
    "get_course_relationships",
    "get_all_curriculums",
    "get_curriculum_details",
    "get_curriculum_structure",
    "retrieve_course_knowledge"
}


async def run_course_agent(
    question: str,
    courses: list[dict] | None = None,
    student_context: dict | None = None
) -> str:

    context = {
        "question": question,
        "validated_courses": courses or [],
        "student_context": student_context or {}
    }

    messages = [
        {
            "role": "system",
            "content": COURSE_SYSTEM_PROMPT
        },
        {
            "role": "user",
            "content": json.dumps(context, ensure_ascii=False)
        }
    ]

    return await run_with_tools(
        messages=messages,
        model=GROQ_REASONING_MODEL,
        tool_names=COURSE_TOOLS
    )