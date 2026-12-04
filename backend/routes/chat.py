from flask import Blueprint, jsonify, request
from sqlite3 import IntegrityError
from backend.services.chat_service import (
    create_session,
    get_session,
    delete_session,
    add_message,
    get_messages,
    update_session_context
)

chat_bp = Blueprint(
    "chat",
    __name__,
    url_prefix="/api/chat"
)


@chat_bp.post("/sessions")
def new_session():
    return jsonify(create_session()), 201


@chat_bp.get("/sessions/<session_id>")
def session_details(session_id):
    session = get_session(session_id)

    if session is None:
        return jsonify({"error": "Session not found"}), 404

    return jsonify(session)


@chat_bp.delete("/sessions/<session_id>")
def remove_session(session_id):
    if not delete_session(session_id):
        return jsonify({"error": "Session not found"}), 404

    return jsonify({"message": "Session deleted"})


@chat_bp.post("/sessions/<session_id>/messages")
def create_message(session_id):
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON body"}), 400

    role = data.get("role")
    content = data.get("content")

    if role not in ("user", "assistant"):
        return jsonify({"error": "Invalid role"}), 400

    if not isinstance(content, str) or not content.strip():
        return jsonify({"error": "Message cannot be empty"}), 400

    message = add_message(session_id, role, content)

    if message is None:
        return jsonify({"error": "Session not found"}), 404

    return jsonify(message), 201


@chat_bp.get("/sessions/<session_id>/messages")
def session_messages(session_id):
    if get_session(session_id) is None:
        return jsonify({"error": "Session not found"}), 404

    return jsonify(get_messages(session_id))


@chat_bp.patch("/sessions/<session_id>/context")
def update_context(session_id):
    if get_session(session_id) is None:
        return jsonify({"error": "Session not found"}), 404

    data = request.get_json(silent=True)

    if not isinstance(data, dict) or not data:
        return jsonify({"error": "Invalid context"}), 400

    allowed_fields = {"course_id", "academic_year", "study_year"}

    if not set(data).issubset(allowed_fields):
        return jsonify({"error": "Unknown context field"}), 400

    for field in ("course_id", "study_year"):
        value = data.get(field)

        if value is not None:
            if type(value) is not int or value < 1:
                return jsonify({"error": f"Invalid {field}"}), 400

    academic_year = data.get("academic_year")

    if academic_year is not None:
        if not isinstance(academic_year, str):
            return jsonify({"error": "Invalid academic_year"}), 400

    try:
        session = update_session_context(session_id, data)
    except IntegrityError:
        return jsonify({"error": "Invalid course reference"}), 400

    return jsonify(session)