import json

from groq.types.chat import ChatCompletionMessageParam

from ai_service.gateway.schemas import GatewayResult
from ai_service.llm.groq_client import generate_structured_response
from ai_service.prompts.gateway_prompt import GATEWAY_SYSTEM_PROMPT


async def classify_request(
    question: str,
    active_course: str | None = None
) -> GatewayResult:

    messages: list[ChatCompletionMessageParam] = [
        {
            "role": "system",
            "content": GATEWAY_SYSTEM_PROMPT
        },
        {
            "role": "user",
            "content": json.dumps({
                "question": question,
                "active_course": active_course
            })
        }
    ]

    response = await generate_structured_response(
        messages=messages,
        schema=GatewayResult.model_json_schema(),
        schema_name="gateway_result"
    )

    return GatewayResult.model_validate_json(response)