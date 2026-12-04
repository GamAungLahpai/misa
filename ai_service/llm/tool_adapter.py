from mcp.types import Tool

from ai_service.mcp.client import list_tools


def convert_mcp_tool(tool: Tool) -> dict:

    return {
        "type": "function",
        "function": {
            "name": tool.name,
            "description": tool.description or "",
            "parameters": tool.inputSchema
        }
    }


async def get_groq_tools() -> list[dict]:

    mcp_tools = await list_tools()

    return [
        convert_mcp_tool(tool)
        for tool in mcp_tools
    ]
