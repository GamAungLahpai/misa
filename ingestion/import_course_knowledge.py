import re
from pathlib import Path

from ai_service.rag.chunker import (
    chunk_text,
    count_tokens,
    MAX_TOKENS,
    CHUNK_OVERLAP
)


BASE_DIR = Path(__file__).resolve().parents[1]
DATA_PATH = BASE_DIR / "data" / "cleaned.md"


PLAIN_HEADINGS = {
    "course assessment criteria",
    "grading criteria",
    "assessment thresholds",
    "weekly schedule (changes are possible)",
    "summary of the course content",
    "technologies and tools",
    "use of ai",
    "factors affecting assessment"
}


def parse_courses(text):
    courses = []

    blocks = re.split(
        r"^##[ \t]+",
        text,
        flags=re.MULTILINE
    )

    for block in blocks[1:]:
        name, _, body = block.partition("\n")

        body = body.strip()

        metadata_block, _, content = body.partition("\n\n")

        metadata = dict(re.findall(
            r"^- ([^:\n]+):\s*([^\n]+)$",
            metadata_block,
            re.MULTILINE
        ))

        if "Course code" not in metadata:
            continue

        if "Implementation code" not in metadata:
            continue

        content = re.sub(
            r"^---[ \t]*$",
            "",
            content,
            flags=re.MULTILINE
        ).strip()

        courses.append({
            "name": name.strip(),
            "course_code": metadata["Course code"],
            "implementation_code": metadata["Implementation code"],
            "source": metadata.get("Source", "Unknown"),
            "data_status": metadata.get("Data status", "Unknown"),
            "content": content
        })

    return courses


def split_sections(content):
    sections = []
    title = "General content"
    lines = []

    for line in content.splitlines():

        heading = re.match(r"^#{3,6}\s+(.+)$", line)

        week = re.match(
            r"^\s*(?:[-*]\s+)?Week\s+(\d+)\b",
            line,
            re.IGNORECASE
        )

        plain = (
            line.strip().rstrip(":").lower()
            in PLAIN_HEADINGS
        )

        if heading or week or plain:

            if any(s.strip() for s in lines):
                sections.append((
                    title,
                    "\n".join(lines).strip()
                ))

            lines = []

            if heading:
                title = heading.group(1).strip()

            elif week:
                title = f"Week {week.group(1)}"
                lines.append(line)

            else:
                title = line.strip().rstrip(":")

        else:
            lines.append(line)

    if any(s.strip() for s in lines):
        sections.append((
            title,
            "\n".join(lines).strip()
        ))

    return sections


def prepare_chunks(courses):
    documents = []

    for course in courses:

        if (
            course["course_code"] == "TX00EY30"
            or course["data_status"].upper().startswith("HOLD")
        ):
            continue

        sections = split_sections(course["content"])

        for section_index, (title, content) in enumerate(sections):

            prefix = f"{course['name']}\nSection: {title}\n\n"

            budget = min(
                MAX_TOKENS,
                250 - count_tokens(prefix)
            )

            if budget <= CHUNK_OVERLAP:
                raise ValueError("Section heading is too long")

            chunks = chunk_text(
                content,
                max_tokens=budget
            )

            for chunk_index, chunk in enumerate(chunks):

                document_id = (
                    f"{course['implementation_code']}"
                    f"_{section_index}_{chunk_index}"
                )

                document = prefix + chunk

                if count_tokens(document) > 254:
                    raise ValueError("Document exceeds token limit")

                documents.append({
                    "id": document_id,
                    "document": document,
                    "metadata": {
                        "course_name": course["name"],
                        "course_code": course["course_code"],
                        "implementation_code": course["implementation_code"],
                        "section": title,
                        "section_index": section_index,
                        "chunk_index": chunk_index,
                        "source": course["source"],
                        "data_status": course["data_status"],
                        "is_synthetic": False,
                        "approved_for_indexing": False
                    }
                })

    return documents


def main():
    text = DATA_PATH.read_text(encoding="utf-8")

    courses = parse_courses(text)
    documents = prepare_chunks(courses)

    print(f"Courses found: {len(courses)}")
    print(f"Chunks prepared: {len(documents)}")

    for course in courses:

        count = sum(
            1 for doc in documents
            if doc["metadata"]["course_code"]
            == course["course_code"]
        )

        print(f"{course['name']}: {count} chunks")

    print("\nPreview completed. Nothing indexed into ChromaDB.")


if __name__ == "__main__":
    main()