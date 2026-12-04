from ai_service.tools.flask_client import get_from_flask


async def get_feedback_summary(course_code: str):
    return await get_from_flask(
        f"/api/feedback/{course_code}/summary"
    )


async def get_rating_distribution(course_code: str):
    return await get_from_flask(
        f"/api/feedback/{course_code}/distribution"
    )