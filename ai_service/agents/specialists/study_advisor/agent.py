import json

from ai_service.config import GROQ_REASONING_MODEL
from ai_service.llm.tool_executor import run_with_tools
from ai_service.prompts.study_advisor_prompt import (
    STUDY_ADVISOR_SYSTEM_PROMPT
)


async def run_study_advisor_agent(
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
            "content": STUDY_ADVISOR_SYSTEM_PROMPT
        },
        {
            "role": "user",
            "content": json.dumps(context, ensure_ascii=False)
        }
    ]

    return await run_with_tools(
        messages=messages,
        model=GROQ_REASONING_MODEL
    )