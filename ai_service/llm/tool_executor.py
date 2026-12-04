import json
from ai_service.config import GROQ_GATEWAY_MODEL
from ai_service.llm.groq_client import generate_completion
from ai_service.llm.tool_adapter import get_groq_tools
from ai_service.mcp.client import call_tool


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
    max_iterations: int = 5,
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

    for _ in range(max_iterations):

        message = await generate_completion(
            messages=messages,
            model=model,
            tools=tools
        )

        if not message.tool_calls:
            return message.content or ""

        messages.append({
            "role": "assistant",
            "content": message.content,
            "tool_calls": [
                call.model_dump()
                for call in message.tool_calls
            ]
        })

        for tool_call in message.tool_calls:

            tool_name = tool_call.function.name

            try:
                arguments = json.loads(
                    tool_call.function.arguments
                )

                print(f"Calling tool: {tool_name}")
                print(f"Arguments: {arguments}")

                if tool_name not in allowed_tools:
                    result = {"error": "Unknown tool"}
                else:
                    result = await execute_tool(
                        tool_name,
                        arguments
                    )

            except Exception:
                result = {"error": "Unable to execute tool"}

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(result)
            })

    raise RuntimeError("Maximum tool iterations reached")