from flask import Blueprint, jsonify, request

from backend.services.course_service import (
    get_all_courses,
    get_course_by_code,
    search_courses,
    get_course_implementations,
    get_course_relationships
)

courses_bp = Blueprint(
    "courses",
    __name__,
    url_prefix="/api/courses"
)


@courses_bp.get("/")
def list_courses():
    return jsonify(get_all_courses())


@courses_bp.get("/search")
def search():
    query = request.args.get("q", "").strip()

    if not query:
        return jsonify({"error": "Search query is required"}), 400

    return jsonify(search_courses(query))


@courses_bp.get("/<course_code>")
def course_details(course_code):
    course = get_course_by_code(course_code)

    if course is None:
        return jsonify({"error": "Course not found"}), 404

    return jsonify(course)

@courses_bp.get("/<course_code>/implementations")
def course_implementations(course_code):
    if get_course_by_code(course_code) is None:
        return jsonify({"error": "Course not found"}), 404

    return jsonify(get_course_implementations(course_code))


@courses_bp.get("/<course_code>/relationships")
def course_relationships(course_code):
    if get_course_by_code(course_code) is None:
        return jsonify({"error": "Course not found"}), 404

    return jsonify(get_course_relationships(course_code))