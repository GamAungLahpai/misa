from contextlib import asynccontextmanager

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

from ai_service.config import MCP_SERVER_URL


@asynccontextmanager
async def connect_mcp():

    async with streamablehttp_client(MCP_SERVER_URL) as (
        read_stream,
        write_stream,
        _
    ):
        async with ClientSession(
            read_stream,
            write_stream
        ) as session:

            await session.initialize()

            yield session


async def list_tools():

    async with connect_mcp() as session:

        result = await session.list_tools()

        return result.tools


async def call_tool(tool_name: str, arguments: dict):

    async with connect_mcp() as session:

        result = await session.call_tool(
            tool_name,
            arguments=arguments
        )

        return result
