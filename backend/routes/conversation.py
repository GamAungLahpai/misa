import httpx

from flask import Blueprint, current_app, jsonify, request

from backend.services.conversation_service import (
    process_conversation
)


conversation_bp = Blueprint(
    "conversation",
    __name__,
    url_prefix="/api/chat"
)


@conversation_bp.post("/sessions/<session_id>/chat")
def chat(session_id):

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid request body"}), 400

    question = data.get("question")

    if not isinstance(question, str) or not question.strip():
        return jsonify({"error": "Question is required"}), 400

    question = question.strip()

    if len(question) > 4000:
        return jsonify({"error": "Question is too long"}), 400

    try:

        result = process_conversation(
            session_id=session_id,
            question=question
        )

        if result is None:
            return jsonify({"error": "Session not found"}), 404

        return jsonify(result), 200

    except httpx.HTTPError:

        current_app.logger.exception("AI service request failed")

        return jsonify({
            "error": "Unable to generate a response. Please try again."
        }), 502