import json
import logging

from ai_service.config import GROQ_GATEWAY_MODEL
from ai_service.llm.groq_client import generate_completion
from ai_service.llm.tool_adapter import get_groq_tools
from ai_service.mcp.client import call_tool


logger = logging.getLogger(__name__)


async def execute_tool(tool_name: str, arguments: dict):

    result = await call_tool(tool_name, arguments)

    if result.isError:
        return {"error": "Tool execution failed"}

    documents = []

    for item in result.content:

        if item.type == "text":
            try:
                documents.append(json.loads(item.text))
            except json.JSONDecodeError:
                documents.append(item.text)

    if len(documents) == 1:
        return documents[0]

    return documents


async def run_with_tools(
    messages: list[dict],
    model: str = GROQ_GATEWAY_MODEL,
    max_iterations: int = 8,
    tool_names: set[str] | None = None
) -> str:

    tools = await get_groq_tools()

    if tool_names is not None:
        tools = [
            tool for tool in tools
            if tool["function"]["name"] in tool_names
        ]

    messages = messages.copy()

    allowed_tools = {
        tool["function"]["name"] for tool in tools
    }

    tool_cache = {}

    for _ in range(max_iterations):

        if not tools:
            break

        message = await generate_completion(
            messages=messages,
            model=model,
            tools=tools
        )

        if not message.tool_calls:
            if message.content:
                return message.content
            break

        messages.append({
            "role": "assistant",
            "content": message.content,
            "tool_calls": [
                call.model_dump()
                for call in message.tool_calls
            ]
        })

        all_cached = True

        for tool_call in message.tool_calls:

            tool_name = tool_call.function.name

            try:
                arguments = json.loads(
                    tool_call.function.arguments
                )

                if not isinstance(arguments, dict):
                    raise ValueError("Invalid tool arguments")

                cache_key = (
                    tool_name,
                    json.dumps(arguments, sort_keys=True)
                )

                if tool_name not in allowed_tools:
                    all_cached = False
                    result = {"error": "Unknown tool"}

                elif cache_key in tool_cache:
                    result = tool_cache[cache_key]

                    logger.debug(
                        "Using cached tool result: %s",
                        tool_name
                    )

                else:
                    all_cached = False

                    logger.debug("Calling tool: %s", tool_name)

                    result = await execute_tool(
                        tool_name,
                        arguments
                    )

                    if not (
                        isinstance(result, dict)
                        and "error" in result
                    ):
                        tool_cache[cache_key] = result

            except Exception:
                all_cached = False

                logger.exception(
                    "Unable to execute tool: %s",
                    tool_name
                )

                result = {"error": "Unable to execute tool"}

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(result)
            })

        if all_cached:
            logger.warning(
                "Repeated tool calls detected"
            )
            break

    # Generate a final answer using the collected information.
    logger.warning("Finalizing response without additional tools")

    messages.append({
        "role": "user",
        "content": (
            "Answer the original question using the information "
            "already available. Do not invent missing academic facts. "
            "If any requested information is unavailable, clearly "
            "explain that limitation while providing a useful answer."
        )
    })

    final_message = await generate_completion(
        messages=messages,
        model=model
    )

    if not final_message.content:
        raise RuntimeError("Unable to generate a final response")

    return final_message.content