import asyncio
import logging
import re
from typing import Any, cast

from groq import AsyncGroq, BadRequestError, RateLimitError
from groq.types.chat import (
    ChatCompletionMessage,
    ChatCompletionMessageParam,
    ChatCompletionToolParam
)

from ai_service.config import (
    GROQ_API_KEY,
    GROQ_GATEWAY_MODEL,
    GROQ_REASONING_MODEL
)


logger = logging.getLogger(__name__)

MAX_RETRY_WAIT = 30.0


def get_retry_delay(error: RateLimitError) -> float | None:

    message = str(error).lower()

    # Do not wait for exhausted daily quotas.
    if any(term in message for term in (
        "tokens per day",
        "requests per day",
        "(tpd)",
        "(rpd)"
    )):
        return None

    retry_after = error.response.headers.get("retry-after")

    delay = None

    if retry_after is not None:
        try:
            delay = float(retry_after)
        except ValueError:
            pass

    # Use the error message when the header is unavailable.
    if delay is None:
        match = re.search(
            r"try again in\s+(\d+(?:\.\d+)?)\s*s\b",
            message
        )

        if match:
            delay = float(match.group(1))

    if delay is None or not 0 <= delay <= MAX_RETRY_WAIT:
        return None

    return min(delay + 0.5, MAX_RETRY_WAIT)


async def generate_completion(
    messages: list[dict],
    model: str = GROQ_GATEWAY_MODEL,
    temperature: float = 0.3,
    max_tokens: int = 2048,
    tools: list[dict] | None = None
) -> ChatCompletionMessage:

    if not GROQ_API_KEY:
        raise ValueError("GROQ_API_KEY is not configured")

    models = [model]

    if (
        model == GROQ_REASONING_MODEL
        and model != GROQ_GATEWAY_MODEL
    ):
        models.append(GROQ_GATEWAY_MODEL)

    async with AsyncGroq(
        api_key=GROQ_API_KEY,
        max_retries=0
    ) as client:

        for index, selected_model in enumerate(models):

            for attempt in range(2):

                try:
                    response = await client.chat.completions.create(
                        model=selected_model,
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

                except RateLimitError as error:

                    # Prefer fallback before waiting.
                    if index < len(models) - 1:
                        logger.warning(
                            "Rate limit reached for %s. Falling back to %s.",
                            selected_model,
                            models[index + 1]
                        )
                        break

                    # Retry the final model only once.
                    if attempt == 1:
                        raise

                    delay = get_retry_delay(error)

                    if delay is None:
                        raise

                    logger.warning(
                        "Temporary rate limit reached for %s. "
                        "Retrying in %.2f seconds.",
                        selected_model,
                        delay
                    )

                    await asyncio.sleep(delay)

    raise RuntimeError("Unable to generate completion")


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

    request_messages = messages.copy()

    async with AsyncGroq(
        api_key=GROQ_API_KEY
    ) as client:

        for attempt in range(2):

            try:
                response = await client.chat.completions.create(
                    model=GROQ_GATEWAY_MODEL,
                    messages=request_messages,
                    temperature=0.1 if attempt == 0 else 0.0,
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

            except BadRequestError as error:

                body = error.body

                if isinstance(body, dict):
                    details = body.get("error", body)
                else:
                    details = {}

                validation_failed = (
                    isinstance(details, dict)
                    and details.get("code") == "json_validate_failed"
                )

                if not validation_failed or attempt == 1:
                    raise

                logger.warning(
                    "Schema validation failed for %s. Retrying once.",
                    schema_name
                )

                request_messages = [
                    {
                        "role": "system",
                        "content": (
                            "Follow the JSON schema exactly. "
                            "Use true and false for booleans, "
                            "not quoted strings. "
                            "Use null for nullable missing values. "
                            "Return only the required JSON structure."
                        )
                    },
                    *messages
                ]

    raise RuntimeError("Structured response generation failed")