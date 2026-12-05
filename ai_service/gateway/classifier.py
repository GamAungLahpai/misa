import json

from groq.types.chat import ChatCompletionMessageParam

from ai_service.gateway.schemas import GatewayResult
from ai_service.llm.groq_client import generate_structured_response
from ai_service.prompts.gateway_prompt import GATEWAY_SYSTEM_PROMPT


async def classify_request(
    question: str,
    active_course: str | None = None,
    conversation_history: list[dict[str, str]] | None = None
) -> GatewayResult:

    context = {
        "question": question,
        "active_course": active_course,
        "conversation_history": (conversation_history or [])[-10:]
    }

    messages: list[ChatCompletionMessageParam] = [
        {
            "role": "system",
            "content": GATEWAY_SYSTEM_PROMPT
        },
        {
            "role": "user",
            "content": json.dumps(context, ensure_ascii=False)
        }
    ]

    result = await generate_structured_response(
        messages=messages,
        schema=GatewayResult.model_json_schema(),
        schema_name="gateway_result"
    )

    if isinstance(result, str):
        return GatewayResult.model_validate_json(result)

    return GatewayResult.model_validate(result)