import json
from pathlib import Path
from collections import defaultdict

from ai_service.rag.chroma_client import get_feedback_collection


BASE_DIR = Path(__file__).resolve().parents[1]
DATA_PATH = BASE_DIR / "data" / "synthetic_feedback.json"

BATCH_SIZE = 100


def prepare_feedback_documents(records):
    documents = []
    counters = defaultdict(int)

    for record in records:

        if record.get("is_synthetic") is not True:
            raise ValueError("Non-synthetic feedback detected")

        course_code = record["course_code"]
        implementation_code = record["implementation_code"]

        comment = record["comment"].strip()

        if not comment:
            continue

        counters[implementation_code] += 1

        document_id = (
            f"feedback_{implementation_code}_"
            f"{counters[implementation_code]:03d}"
        )

        documents.append({
            "id": document_id,
            "document": comment,
            "metadata": {
                "course_code": course_code,
                "implementation_code": implementation_code,
                "document_type": "student_feedback",
                "overall_rating": record["overall_rating"],
                "difficulty_rating": record["difficulty_rating"],
                "workload_hours_per_week": record["workload_hours_per_week"],
                "teaching_rating": record["teaching_rating"],
                "content_rating": record["content_rating"],
                "is_synthetic": True
            }
        })

    return documents


def index_feedback_documents(documents):
    collection = get_feedback_collection()

    for start in range(0, len(documents), BATCH_SIZE):

        batch = documents[start:start + BATCH_SIZE]

        collection.upsert(
            ids=[doc["id"] for doc in batch],
            documents=[doc["document"] for doc in batch],
            metadatas=[doc["metadata"] for doc in batch]
        )

        print(f"Indexed {start + len(batch)}/{len(documents)}")

    return collection.count()


def main():
    records = json.loads(
        DATA_PATH.read_text(encoding="utf-8")
    )

    documents = prepare_feedback_documents(records)

    print(f"Feedback records found: {len(records)}")
    print(f"Documents prepared: {len(documents)}")

    total = index_feedback_documents(documents)

    print(f"Total documents in collection: {total}")


if __name__ == "__main__":
    main()