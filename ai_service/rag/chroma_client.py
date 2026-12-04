import chromadb

from ai_service.config import CHROMA_PATH


client = chromadb.PersistentClient(
    path=str(CHROMA_PATH)
)


def get_course_collection():
    return client.get_or_create_collection(
        name="course_knowledge"
    )


def get_feedback_collection():
    return client.get_or_create_collection(
        name="student_feedback"
    )