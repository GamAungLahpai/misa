import re
from pathlib import Path

from backend.database.db import get_connection, init_db

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_PATH = BASE_DIR / "data" / "cleaned.md"


def parse_academic_data(text):
    overview, details = text.split("## Detailed course records", 1)
    sections = []
    courses = []

    for line in overview.splitlines():
        if not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if len(cells) == 2 and cells[1].isdigit() and cells[0] != "Total":
            sections.append((cells[0], int(cells[1])))
        elif len(cells) == 4 and cells[2].isdigit():
            category, name, credits, _ = cells
            if category == "Special Professional Course":
                category = "Advanced Professional Studies"
            courses.append({
                "name": name, "course_code": None,
                "implementation_code": None, "credits": int(credits),
                "category": category,
            })

    for match in re.finditer(r"^## ([^\n]+)\n(.*?)(?=^## |\Z)", details, re.M | re.S):
        name, body = match.groups()
        metadata = dict(re.findall(r"^- ([^:\n]+): (.+)$", body, re.M))
        if "Course code" not in metadata:
            continue
        courses.append({
            "name": name.strip(),
            "course_code": metadata["Course code"],
            "implementation_code": metadata["Implementation code"],
            "credits": float(metadata["Credits"].split()[0]),
            "category": metadata["Curriculum category"],
        })

    return sections, courses


def import_academic_data():
    sections, courses = parse_academic_data(DATA_PATH.read_text(encoding="utf-8"))
    if not sections or not courses:
        raise ValueError("No academic records found. Check cleaned.md format.")

    init_db()
    conn = get_connection()
    try:
        with conn:
            conn.execute("""
                INSERT INTO curriculums
                    (curriculum_code, programme_name, specialization, total_credits, curriculum_year)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(curriculum_code) DO UPDATE SET
                    programme_name = excluded.programme_name,
                    specialization = excluded.specialization,
                    total_credits = excluded.total_credits,
                    curriculum_year = excluded.curriculum_year
            """, ("TXL24S1", "Information Technology", "Software Engineering: Machine Learning", 240, 2024))
            curriculum_id = conn.execute(
                "SELECT id FROM curriculums WHERE curriculum_code = ?", ("TXL24S1",)
            ).fetchone()[0]

            section_ids = {}
            for name, credits in sections:
                row = conn.execute(
                    "SELECT id FROM curriculum_sections WHERE curriculum_id = ? AND name = ?",
                    (curriculum_id, name),
                ).fetchone()
                if row is None:
                    section_id = conn.execute(
                        "INSERT INTO curriculum_sections (curriculum_id, name, required_credits) VALUES (?, ?, ?)",
                        (curriculum_id, name, credits),
                    ).lastrowid
                else:
                    section_id = row[0]
                    conn.execute("UPDATE curriculum_sections SET required_credits = ? WHERE id = ?", (credits, section_id))
                section_ids[name] = section_id

            for course in courses:
                code = course["course_code"]
                if code is None:
                    row = conn.execute(
                        "SELECT id FROM courses WHERE course_code IS NULL AND name = ?", (course["name"],)
                    ).fetchone()
                else:
                    row = conn.execute("SELECT id FROM courses WHERE course_code = ?", (code,)).fetchone()
                if row is None:
                    course_id = conn.execute(
                        "INSERT INTO courses (course_code, name, credits) VALUES (?, ?, ?)",
                        (code, course["name"], course["credits"]),
                    ).lastrowid
                else:
                    course_id = row[0]
                    conn.execute("UPDATE courses SET name = ?, credits = ? WHERE id = ?", (course["name"], course["credits"], course_id))

                conn.execute(
                    "INSERT INTO curriculum_courses (section_id, course_id) VALUES (?, ?) ON CONFLICT(section_id, course_id) DO NOTHING",
                    (section_ids[course["category"]], course_id),
                )
                if course["implementation_code"]:
                    conn.execute("""
                        INSERT INTO course_implementations (course_id, implementation_code)
                        VALUES (?, ?)
                        ON CONFLICT(implementation_code) DO NOTHING
                    """, (course_id, course["implementation_code"]))

        for table in ("curriculums", "curriculum_sections", "courses", "curriculum_courses", "course_implementations"):
            count = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            print(f"{table}: {count}")
    finally:
        conn.close()


if __name__ == "__main__":
    import_academic_data()
