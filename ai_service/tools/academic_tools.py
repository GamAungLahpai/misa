from ai_service.tools.flask_client import get_from_flask


async def get_all_courses():
    return await get_from_flask("/api/courses/")


async def search_courses(query: str):
    return await get_from_flask(
        "/api/courses/search",
        params={"q": query}
    )


async def get_course_details(course_code: str):
    return await get_from_flask(
        f"/api/courses/{course_code}"
    )


async def get_course_implementations(course_code: str):
    return await get_from_flask(
        f"/api/courses/{course_code}/implementations"
    )


async def get_course_relationships(course_code: str):
    return await get_from_flask(
        f"/api/courses/{course_code}/relationships"
    )


async def get_all_curriculums():
    return await get_from_flask("/api/curriculums/")


async def get_curriculum_details(curriculum_code: str):
    return await get_from_flask(
        f"/api/curriculums/{curriculum_code}"
    )


async def get_curriculum_structure(curriculum_code: str):
    return await get_from_flask(
        f"/api/curriculums/{curriculum_code}/structure"
    )