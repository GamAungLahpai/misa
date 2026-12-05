import os
from typing import Any

import httpx


AI_SERVICE_URL = os.getenv(
    "AI_SERVICE_URL",
    "http://127.0.0.1:8000"
)


def send_chat_request(
    question: str,
    active_course: str | None = None,
    student_context: dict[str, Any] | None = None
) -> dict[str, Any]:

    payload = {
        "question": question,
        "active_course": active_course,
        "student_context": student_context or {}
    }

    with httpx.Client(timeout=300.0) as client:

        response = client.post(
            f"{AI_SERVICE_URL}/chat",
            json=payload
        )

        response.raise_for_status()

        return response.json()