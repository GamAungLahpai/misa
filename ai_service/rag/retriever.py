from ai_service.rag.chroma_client import (
    get_course_collection,
    get_feedback_collection
)


def retrieve_documents(collection, query, where, top_k=5):

    if collection.count() == 0:
        return []

    results = collection.query(
        query_texts=[query],
        n_results=min(top_k, collection.count()),
        where=where,
        include=["documents", "metadatas", "distances"]
    )

    documents = []

    for i, document_id in enumerate(results["ids"][0]):

        documents.append({
            "id": document_id,
            "document": results["documents"][0][i],
            "metadata": results["metadatas"][0][i],
            "distance": results["distances"][0][i]
        })

    return documents


def retrieve_course_knowledge(
    query: str,
    course_code: str,
    top_k: int = 5
):

    collection = get_course_collection()

    return retrieve_documents(
        collection=collection,
        query=query,
        where={
            "$and": [
                {"course_code": course_code.upper().strip()},
                {"approved_for_indexing": True}
            ]
        },
        top_k=top_k
    )

def retrieve_feedback(
    query: str,
    course_code: str,
    top_k: int = 5,
    min_difficulty: int | None = None
):
    collection = get_feedback_collection()

    conditions = [
        {"course_code": course_code.upper().strip()},
        {"is_synthetic": True}
    ]

    if min_difficulty is not None:
        conditions.append({
            "difficulty_rating": {
                "$gte": min_difficulty
            }
        })

    return retrieve_documents(
        collection=collection,
        query=query,
        where={"$and": conditions},
        top_k=top_k
    )

def retrieve_all_feedback(course_code: str):

    collection = get_feedback_collection()

    results = collection.get(
        where={
            "$and": [
                {"course_code": course_code.upper().strip()},
                {"is_synthetic": True}
            ]
        },
        include=["documents", "metadatas"]
    )

    documents = []

    for i, document_id in enumerate(results["ids"]):

        documents.append({
            "id": document_id,
            "document": results["documents"][i],
            "metadata": results["metadatas"][i]
        })

    return documents