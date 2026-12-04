from collections.abc import Awaitable, Callable

from a2a.helpers import new_text_message
from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events import EventQueue
from a2a.utils.errors import (
    InvalidParamsError,
    TaskNotCancelableError
)
from pydantic import ValidationError

from ai_service.agents.common.schemas import AgentRequest


AgentHandler = Callable[[AgentRequest], Awaitable[str]]


class MisaAgentExecutor(AgentExecutor):

    def __init__(self, handler: AgentHandler):
        self.handler = handler

    async def execute(
        self,
        context: RequestContext,
        event_queue: EventQueue
    ) -> None:

        metadata = context.metadata

        try:
            request = AgentRequest(
                question=context.get_user_input(),
                courses=metadata.get("courses", []),
                student_context=metadata.get("student_context", {})
            )

        except ValidationError as error:
            raise InvalidParamsError(
                "Invalid agent request."
            ) from error

        answer = await self.handler(request)

        await event_queue.enqueue_event(
            new_text_message(
                text=answer,
                media_type="text/plain",
                context_id=context.context_id
            )
        )

    async def cancel(
        self,
        context: RequestContext,
        event_queue: EventQueue
    ) -> None:

        raise TaskNotCancelableError()