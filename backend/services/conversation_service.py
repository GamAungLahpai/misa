from typing import Any

from backend.services.ai_client import send_chat_request
from backend.services.chat_service import (
    get_session,
    get_messages,
    add_message,
    update_session_context
)
from backend.services.course_service import get_all_courses


HISTORY_LIMIT = 10
MESSAGE_LENGTH_LIMIT = 1500


def resolve_active_course(course_id: int | None) -> str | None:

    if course_id is None:
        return None

    for course in get_all_courses():

        if course["id"] == course_id:
            return course["course_code"]

    return None


def get_recent_history(session_id: str) -> list[dict[str, str]]:

    messages = get_messages(session_id)

    return [
        {
            "role": message["role"],
            "content": message["content"][:MESSAGE_LENGTH_LIMIT]
        }
        for message in messages[-HISTORY_LIMIT:]
        if message["role"] in ("user", "assistant")
    ]


def process_conversation(
    session_id: str,
    question: str
) -> dict[str, Any] | None:

    session = get_session(session_id)

    if session is None:
        return None

    session = dict(session)

    active_course = resolve_active_course(
        session.get("course_id")
    )

    student_context = {
        key: session[key]
        for key in ("academic_year", "study_year")
        if session.get(key) is not None
    }

    student_context["conversation_history"] = get_recent_history(
        session_id
    )

    add_message(
        session_id=session_id,
        role="user",
        content=question
    )

    result = send_chat_request(
        question=question,
        active_course=active_course,
        student_context=student_context
    )

    add_message(
        session_id=session_id,
        role="assistant",
        content=result["answer"]
    )

    context_updates = {}

    if result["route"] != "clarification":

        courses = result["courses"]

        if len(courses) == 1:
            context_updates["course_id"] = courses[0]["id"]

        elif len(courses) > 1:
            context_updates["course_id"] = None

        if result.get("academic_year"):
            context_updates["academic_year"] = result["academic_year"]

    if context_updates:
        update_session_context(
            session_id,
            context_updates
        )

    return {
        "session_id": session_id,
        "answer": result["answer"]
    }