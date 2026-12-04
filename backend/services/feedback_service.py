from backend.database.db import get_connection


def get_feedback_summary(course_code):
    conn = get_connection()

    try:
        row = conn.execute(
            """
            SELECT
                c.course_code,
                c.name AS course_name,
                COUNT(cf.id) AS total_feedback,
                ROUND(AVG(cf.overall_rating), 2) AS average_overall,
                ROUND(AVG(cf.difficulty_rating), 2) AS average_difficulty,
                ROUND(AVG(cf.workload_hours_per_week), 2) AS average_workload,
                ROUND(AVG(cf.teaching_rating), 2) AS average_teaching,
                ROUND(AVG(cf.content_rating), 2) AS average_content
            FROM course_feedback cf
            JOIN course_implementations ci
                ON cf.implementation_id = ci.id
            JOIN courses c
                ON ci.course_id = c.id
            WHERE c.course_code = ?
                AND cf.is_synthetic = 1
            GROUP BY c.id
            """,
            (course_code.upper().strip(),)
        ).fetchone()

        return dict(row) if row else None

    finally:
        conn.close()


def get_rating_distribution(course_code):
    conn = get_connection()

    try:
        rows = conn.execute(
            """
            SELECT
                cf.overall_rating AS rating,
                COUNT(*) AS count
            FROM course_feedback cf
            JOIN course_implementations ci
                ON cf.implementation_id = ci.id
            JOIN courses c
                ON ci.course_id = c.id
            WHERE c.course_code = ?
                AND cf.is_synthetic = 1
            GROUP BY cf.overall_rating
            ORDER BY cf.overall_rating
            """,
            (course_code.upper().strip(),)
        ).fetchall()

        distribution = {rating: 0 for rating in range(1, 6)}

        for row in rows:
            distribution[row["rating"]] = row["count"]

        return distribution

    finally:
        conn.close()