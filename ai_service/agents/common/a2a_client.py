import httpx

from a2a.client import ClientConfig, create_client
from a2a.helpers import new_text_message, get_message_text
from a2a.types import Role, SendMessageRequest

from ai_service.agents.common.agent_registry import get_agent
from ai_service.agents.common.schemas import AgentRequest


async def call_agent(
    agent_id: str,
    request: AgentRequest
) -> str:

    agent = get_agent(agent_id)

    async with httpx.AsyncClient(timeout=120.0) as http_client:

        config = ClientConfig(
            streaming=False,
            httpx_client=http_client
        )

        client = await create_client(
            agent=agent.url,
            client_config=config
        )

        message = new_text_message(
            text=request.question,
            role=Role.ROLE_USER
        )

        a2a_request = SendMessageRequest(
            message=message
        )

        a2a_request.metadata.update({
            "courses": request.courses,
            "student_context": request.student_context
        })

        try:
            async for response in client.send_message(a2a_request):

                if response.HasField("message"):
                    return get_message_text(response.message)

            raise RuntimeError(
                f"No message returned by {agent.name}"
            )

        finally:
            await client.close()