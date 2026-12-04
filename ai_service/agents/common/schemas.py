from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class AgentRequest(BaseModel):

    model_config = ConfigDict(str_strip_whitespace=True)

    question: str = Field(min_length=1)
    courses: list[dict[str, Any]] = Field(default_factory=list)
    student_context: dict[str, Any] = Field(default_factory=dict)