import json

from typing import Any

from groq.types.chat import ChatCompletionMessageParam

from ai_service.config import GROQ_REASONING_MODEL
from ai_service.llm.groq_client import generate_response
from ai_service.orchestration.executor import AgentResult
from ai_service.prompts.synthesizer_prompt import (
    SYNTHESIZER_SYSTEM_PROMPT
)


async def synthesize_response(
    question: str,
    results: list[AgentResult],
    student_context: dict[str, Any] | None = None
) -> str:

    successful_results = [
        result
        for result in results
        if result.success and result.answer
    ]

    if not successful_results:
        return (
            "I couldn't retrieve the information needed "
            "to answer your question right now. "
            "Please try again."
        )

    if len(results) == 1 and len(successful_results) == 1:
        return successful_results[0].answer or ""

    context = {
        "original_question": question,
        "student_context": student_context or {},
        "specialist_responses": [
            {
                "agent_id": result.agent_id,
                "question": result.question,
                "answer": result.answer
            }
            for result in successful_results
        ],
        "unavailable_information": [
            result.question
            for result in results
            if not result.success or not result.answer
        ]
    }

    messages: list[ChatCompletionMessageParam] = [
        {
            "role": "system",
            "content": SYNTHESIZER_SYSTEM_PROMPT
        },
        {
            "role": "user",
            "content": json.dumps(
                context,
                ensure_ascii=False
            )
        }
    ]

    return await generate_response(
        messages=messages,
        model=GROQ_REASONING_MODEL,
        temperature=0.4,
        max_tokens=2048
    )