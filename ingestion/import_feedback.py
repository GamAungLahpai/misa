import json
from pathlib import Path

from backend.database.db import get_connection

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_PATH = BASE_DIR / "data" / "synthetic_feedback.json"


def import_feedback():
    feedback_records = json.loads(
        DATA_PATH.read_text(encoding="utf-8")
    )

    conn = get_connection()

    try:
        with conn:
            implementation_ids = {}

            for feedback in feedback_records:
                if feedback["is_synthetic"] is not True:
                    raise ValueError("Only synthetic feedback is allowed")

                code = feedback["implementation_code"]

                if code not in implementation_ids:
                    row = conn.execute(
                        """
                        SELECT id FROM course_implementations
                        WHERE implementation_code = ?
                        """,
                        (code,)
                    ).fetchone()

                    if row is None:
                        raise ValueError(
                            f"Implementation not found: {code}"
                        )

                    implementation_ids[code] = row["id"]

            # Replace existing synthetic feedback for imported implementations
            for implementation_id in implementation_ids.values():
                conn.execute(
                    """
                    DELETE FROM course_feedback
                    WHERE implementation_id = ?
                    AND is_synthetic = 1
                    """,
                    (implementation_id,)
                )

            for feedback in feedback_records:
                conn.execute(
                    """
                    INSERT INTO course_feedback (
                        implementation_id,
                        overall_rating,
                        difficulty_rating,
                        workload_hours_per_week,
                        teaching_rating,
                        content_rating,
                        comment,
                        is_synthetic
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        implementation_ids[
                            feedback["implementation_code"]
                        ],
                        feedback["overall_rating"],
                        feedback["difficulty_rating"],
                        feedback["workload_hours_per_week"],
                        feedback["teaching_rating"],
                        feedback["content_rating"],
                        feedback["comment"],
                        1
                    )
                )

        print(f"Imported {len(feedback_records)} feedback records.")

    finally:
        conn.close()


if __name__ == "__main__":
    import_feedback()