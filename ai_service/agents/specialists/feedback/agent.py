import asyncio
import json

from ai_service.config import GROQ_REASONING_MODEL
from ai_service.llm.groq_client import generate_response
from ai_service.llm.tool_executor import execute_tool
from ai_service.prompts.feedback_prompt import FEEDBACK_SYSTEM_PROMPT


async def run_feedback_agent(
    question: str,
    course_code: str,
    student_context: dict | None = None
) -> str:

    statistics, feedback = await asyncio.gather(
        execute_tool(
            "get_feedback_summary",
            {"course_code": course_code}
        ),
        execute_tool(
            "retrieve_all_feedback",
            {"course_code": course_code}
        )
    )

    for result in (statistics, feedback):
        if isinstance(result, dict) and "error" in result:
            raise RuntimeError(result["error"])

    context = {
        "course_code": course_code,
        "question": question,
        "student_context": student_context or {},
        "statistics": statistics,
        "feedback": feedback
    }

    messages = [
        {
            "role": "system",
            "content": FEEDBACK_SYSTEM_PROMPT
        },
        {
            "role": "user",
            "content": json.dumps(context, ensure_ascii=False)
        }
    ]

    return await generate_response(
        messages=messages,
        model=GROQ_REASONING_MODEL,
        temperature=0.5,
        max_tokens=2048
    )