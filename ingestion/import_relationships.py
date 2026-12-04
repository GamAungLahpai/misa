from backend.database.db import get_connection

RELATIONSHIPS = [
    ("TX00EY33", "TX00EY32", "prerequisite"),
    ("TX00EY34", "TX00EY33", "parallel"),
    ("TX00EY30", "TX00EY27", "prerequisite"),
    ("TX00EY25", "TX00EY27", "recommended_parallel"),
    ("TX00EY23", "TX00EY24", "parallel"),
    ("TX00EY22", "TX00EY21", "builds_on"),
]


def import_relationships():
    conn = get_connection()

    try:
        with conn:
            for source, target, relationship in RELATIONSHIPS:
                conn.execute(
                    """
                    INSERT OR IGNORE INTO course_relationships (
                        source_course_id,
                        target_course_id,
                        relationship_type
                    )
                    VALUES (
                        (SELECT id FROM courses WHERE course_code = ?),
                        (SELECT id FROM courses WHERE course_code = ?),
                        ?
                    )
                    """,
                    (source, target, relationship)
                )

        count = conn.execute(
            "SELECT COUNT(*) FROM course_relationships"
        ).fetchone()[0]

        print(f"Course relationships in database: {count}")

    finally:
        conn.close()


if __name__ == "__main__":
    import_relationships()