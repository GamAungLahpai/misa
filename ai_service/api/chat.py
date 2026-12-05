import logging

from fastapi import APIRouter, HTTPException

from ai_service.api.schemas import ChatRequest, ChatResponse
from ai_service.orchestration.orchestrator import (
    orchestrate_request
)


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/chat",
    tags=["Chat"]
)


@router.post("", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:

    try:
        result = await orchestrate_request(
            question=request.question,
            active_course=request.active_course,
            student_context=request.student_context
        )

        return ChatResponse.model_validate(result)

    except Exception as error:

        logger.exception("Chat request failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to process the chat request."
        ) from error