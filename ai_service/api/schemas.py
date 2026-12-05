from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class ChatRequest(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid"
    )

    question: str = Field(min_length=1, max_length=4000)
    active_course: str | None = None

    student_context: dict[str, Any] = Field(
        default_factory=dict
    )


class ChatResponse(BaseModel):

    answer: str
    intent: str
    route: str
    courses: list[dict[str, Any]]
    academic_year: str | None