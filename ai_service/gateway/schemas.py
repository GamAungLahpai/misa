from typing import Literal

from pydantic import BaseModel, ConfigDict


class GatewayResult(BaseModel):

    model_config = ConfigDict(extra="forbid")

    intent: Literal[
        "course_info",
        "feedback_analysis",
        "study_advice",
        "academic_planning",
        "general",
        "out_of_scope"
    ]

    course_references: list[str]
    academic_year: str | None
    requires_planning: bool