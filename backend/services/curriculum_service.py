from backend.database.db import get_connection


def get_all_curriculums():
    conn = get_connection()

    try:
        rows = conn.execute(
            """
            SELECT *
            FROM curriculums
            """
        ).fetchall()

        return [dict(row) for row in rows]

    finally:
        conn.close()


def get_curriculum_by_code(curriculum_code):
    conn = get_connection()

    try:
        row = conn.execute(
            """
            SELECT *
            FROM curriculums
            WHERE curriculum_code = ?
            """,
            (curriculum_code.upper().strip(),)
        ).fetchone()

        return dict(row) if row else None

    finally:
        conn.close()


def get_curriculum_structure(curriculum_code):
    conn = get_connection()

    try:
        curriculum = get_curriculum_by_code(curriculum_code)

        if curriculum is None:
            return None

        sections = conn.execute(
            """
            SELECT *
            FROM curriculum_sections
            WHERE curriculum_id = ?
            ORDER BY id
            """,
            (curriculum["id"],)
        ).fetchall()

        curriculum["sections"] = []

        for section in sections:
            section_data = dict(section)

            courses = conn.execute(
                """
                SELECT c.*
                FROM courses c
                JOIN curriculum_courses cc
                    ON c.id = cc.course_id
                WHERE cc.section_id = ?
                ORDER BY cc.id
                """,
                (section["id"],)
            ).fetchall()

            section_data["courses"] = [
                dict(course) for course in courses
            ]

            curriculum["sections"].append(section_data)

        return curriculum

    finally:
        conn.close()