from flask import Blueprint, jsonify

from backend.services.curriculum_service import (
    get_all_curriculums,
    get_curriculum_by_code,
    get_curriculum_structure
)

curriculum_bp = Blueprint(
    "curriculum",
    __name__,
    url_prefix="/api/curriculums"
)


@curriculum_bp.get("/")
def list_curriculums():
    return jsonify(get_all_curriculums())


@curriculum_bp.get("/<curriculum_code>")
def curriculum_details(curriculum_code):
    curriculum = get_curriculum_by_code(curriculum_code)

    if curriculum is None:
        return jsonify({"error": "Curriculum not found"}), 404

    return jsonify(curriculum)


@curriculum_bp.get("/<curriculum_code>/structure")
def curriculum_structure(curriculum_code):
    curriculum = get_curriculum_structure(curriculum_code)

    if curriculum is None:
        return jsonify({"error": "Curriculum not found"}), 404

    return jsonify(curriculum)