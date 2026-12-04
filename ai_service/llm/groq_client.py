from typing import cast
from typing import Any
from groq import AsyncGroq
from groq.types.chat import (
    ChatCompletionMessage,
    ChatCompletionMessageParam,
    ChatCompletionToolParam
)

from ai_service.config import (
    GROQ_API_KEY,
    GROQ_GATEWAY_MODEL
)


async def generate_completion(
    messages: list[dict],
    model: str = GROQ_GATEWAY_MODEL,
    temperature: float = 0.3,
    max_tokens: int = 2048,
    tools: list[dict] | None = None
) -> ChatCompletionMessage:

    if not GROQ_API_KEY:
        raise ValueError("GROQ_API_KEY is not configured")

    async with AsyncGroq(api_key=GROQ_API_KEY) as client:
        response = await client.chat.completions.create(
            model=model,
            messages=cast(
                list[ChatCompletionMessageParam],
                cast(object, messages)
            ),
            temperature=temperature,
            max_completion_tokens=max_tokens,
            tools=cast(
                list[ChatCompletionToolParam],
                cast(object, tools)
            ) if tools else None,
            tool_choice="auto" if tools else "none"
        )

        return response.choices[0].message


async def generate_response(
    messages: list[dict],
    model: str = GROQ_GATEWAY_MODEL,
    temperature: float = 0.3,
    max_tokens: int = 1024
) -> str:

    message = await generate_completion(
        messages=messages,
        model=model,
        temperature=temperature,
        max_tokens=max_tokens
    )

    return message.content or ""

async def generate_structured_response(
    messages: list[ChatCompletionMessageParam],
    schema: dict[str, Any],
    schema_name: str
) -> str:

    if not GROQ_API_KEY:
        raise ValueError("GROQ_API_KEY is not configured")

    async with AsyncGroq(api_key=GROQ_API_KEY) as client:

        response = await client.chat.completions.create(
            model=GROQ_GATEWAY_MODEL,
            messages=messages,
            temperature=0.1,
            max_completion_tokens=2048,
            response_format={
                "type": "json_schema",
                "json_schema": {
                    "name": schema_name,
                    "strict": True,
                    "schema": schema
                }
            }
        )

        return response.choices[0].message.content or ""