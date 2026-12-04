from uuid import uuid4

from backend.database.db import get_connection


def create_session():
    conn = get_connection()

    try:
        session_id = str(uuid4())

        conn.execute(
            """
            INSERT INTO chat_sessions (id)
            VALUES (?)
            """,
            (session_id,)
        )

        conn.commit()

        return get_session(session_id)

    finally:
        conn.close()


def get_session(session_id):
    conn = get_connection()

    try:
        row = conn.execute(
            """
            SELECT *
            FROM chat_sessions
            WHERE id = ?
            """,
            (session_id,)
        ).fetchone()

        return dict(row) if row else None

    finally:
        conn.close()


def delete_session(session_id):
    conn = get_connection()

    try:
        cursor = conn.execute(
            """
            DELETE FROM chat_sessions
            WHERE id = ?
            """,
            (session_id,)
        )

        conn.commit()

        return cursor.rowcount > 0

    finally:
        conn.close()

def add_message(session_id, role, content):
    if role not in ("user", "assistant"):
        raise ValueError("Invalid message role")

    if not content.strip():
        raise ValueError("Message cannot be empty")

    conn = get_connection()

    try:
        if get_session(session_id) is None:
            return None

        cursor = conn.execute(
            """
            INSERT INTO chat_messages (session_id, role, content)
            VALUES (?, ?, ?)
            """,
            (session_id, role, content.strip())
        )

        message_id = cursor.lastrowid

        conn.execute(
            """
            UPDATE chat_sessions
            SET updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (session_id,)
        )

        conn.commit()

        row = conn.execute(
            """
            SELECT *
            FROM chat_messages
            WHERE id = ?
            """,
            (message_id,)
        ).fetchone()

        return dict(row)

    finally:
        conn.close()


def get_messages(session_id):
    conn = get_connection()

    try:
        rows = conn.execute(
            """
            SELECT *
            FROM chat_messages
            WHERE session_id = ?
            ORDER BY id ASC
            """,
            (session_id,)
        ).fetchall()

        return [dict(row) for row in rows]

    finally:
        conn.close()


def update_session_context(session_id, context):
    allowed_fields = (
        "course_id",
        "academic_year",
        "study_year"
    )

    updates = []
    values = []

    for field in allowed_fields:
        if field in context:
            updates.append(f"{field} = ?")
            values.append(context[field])

    if not updates:
        return get_session(session_id)

    updates.append("updated_at = CURRENT_TIMESTAMP")
    values.append(session_id)

    conn = get_connection()

    try:
        conn.execute(
            f"""
            UPDATE chat_sessions
            SET {", ".join(updates)}
            WHERE id = ?
            """,
            values
        )

        conn.commit()

        return get_session(session_id)

    finally:
        conn.close()