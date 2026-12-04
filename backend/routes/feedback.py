from flask import Blueprint, jsonify

from backend.services.feedback_service import (
    get_feedback_summary,
    get_rating_distribution
)
from backend.services.course_service import get_course_by_code


feedback_bp = Blueprint(
    "feedback",
    __name__,
    url_prefix="/api/feedback"
)


@feedback_bp.get("/<course_code>/summary")
def feedback_summary(course_code):
    if get_course_by_code(course_code) is None:
        return jsonify({"error": "Course not found"}), 404

    summary = get_feedback_summary(course_code)

    if summary is None:
        return jsonify({"error": "No feedback available"}), 404

    summary["is_synthetic"] = True

    return jsonify(summary)


@feedback_bp.get("/<course_code>/distribution")
def rating_distribution(course_code):
    if get_course_by_code(course_code) is None:
        return jsonify({"error": "Course not found"}), 404

    return jsonify({
        "course_code": course_code.upper().strip(),
        "is_synthetic": True,
        "distribution": get_rating_distribution(course_code)
    })