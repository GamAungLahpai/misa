from backend.database.db import get_connection


def get_all_courses():
    conn = get_connection()

    try:
        rows = conn.execute(
            """
            SELECT id, course_code, name, credits
            FROM courses
            ORDER BY name
            """
        ).fetchall()

        return [dict(row) for row in rows]

    finally:
        conn.close()


def get_course_by_code(course_code):
    conn = get_connection()

    try:
        row = conn.execute(
            """
            SELECT *
            FROM courses
            WHERE course_code = ?
            """,
            (course_code.upper().strip(),)
        ).fetchone()

        return dict(row) if row else None

    finally:
        conn.close()


def search_courses(query):
    conn = get_connection()

    try:
        keyword = f"%{query.strip()}%"

        rows = conn.execute(
            """
            SELECT id, course_code, name, credits
            FROM courses
            WHERE name LIKE ? OR course_code LIKE ?
            ORDER BY name
            """,
            (keyword, keyword)
        ).fetchall()

        return [dict(row) for row in rows]

    finally:
        conn.close()

def get_course_implementations(course_code):
    conn = get_connection()

    try:
        rows = conn.execute(
            """
            SELECT ci.*
            FROM course_implementations ci
            JOIN courses c ON ci.course_id = c.id
            WHERE c.course_code = ?
            ORDER BY ci.academic_year DESC
            """,
            (course_code.upper().strip(),)
        ).fetchall()

        return [dict(row) for row in rows]

    finally:
        conn.close()


def get_course_relationships(course_code):
    conn = get_connection()

    try:
        rows = conn.execute(
            """
            SELECT
                source.course_code AS source_code,
                source.name AS source_name,
                target.course_code AS target_code,
                target.name AS target_name,
                cr.relationship_type
            FROM course_relationships cr
            JOIN courses source ON cr.source_course_id = source.id
            JOIN courses target ON cr.target_course_id = target.id
            WHERE source.course_code = ?
                OR target.course_code = ?
            """,
            (
                course_code.upper().strip(),
                course_code.upper().strip()
            )
        ).fetchall()

        return [dict(row) for row in rows]

    finally:
        conn.close()