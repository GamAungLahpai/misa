from mcp.server.fastmcp import FastMCP

from ai_service.tools.academic_tools import (
    get_all_courses,
    search_courses,
    get_course_details,
    get_course_implementations,
    get_course_relationships,
    get_all_curriculums,
    get_curriculum_details,
    get_curriculum_structure
)

from ai_service.tools.feedback_tools import (
    get_feedback_summary,
    get_rating_distribution
)

from ai_service.rag.retriever import (
    retrieve_course_knowledge,
    retrieve_feedback,
    retrieve_all_feedback
)

mcp = FastMCP(
    "MISA Academic Tools",
    host="127.0.0.1",
    port=8001,
    json_response=True,
    stateless_http=True
)

# Academic tools

mcp.add_tool(
    get_all_courses,
    description="Retrieve all available courses."
)

mcp.add_tool(
    search_courses,
    description="Search courses by name or course code."
)

mcp.add_tool(
    get_course_details,
    description="Retrieve course details using a course code."
)

mcp.add_tool(
    get_course_implementations,
    description="Retrieve available implementations of a course."
)

mcp.add_tool(
    get_course_relationships,
    description="Retrieve course prerequisites and relationships."
)

mcp.add_tool(
    get_all_curriculums,
    description="Retrieve all available curricula."
)

mcp.add_tool(
    get_curriculum_details,
    description="Retrieve curriculum details by curriculum code."
)

mcp.add_tool(
    get_curriculum_structure,
    description="Retrieve curriculum sections, courses and credits."
)

# Feedback tools

mcp.add_tool(
    get_feedback_summary,
    description="Retrieve numerical statistics from synthetic course feedback."
)

mcp.add_tool(
    get_rating_distribution,
    description="Retrieve rating distribution from synthetic course feedback."
)

# RAG tools

mcp.add_tool(
    retrieve_course_knowledge,
    description=(
        "Retrieve relevant approved academic documents "
        "for a specific course and question."
    )
)

mcp.add_tool(
    retrieve_feedback,
    description=(
        "Search synthetic student feedback for specific "
        "topics, challenges or learning experiences."
    )
)

mcp.add_tool(
    retrieve_all_feedback,
    description=(
        "Retrieve all synthetic feedback comments for a "
        "specific course for broad qualitative analysis."
    )
)

if __name__ == "__main__":
    mcp.run(transport="streamable-http")