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