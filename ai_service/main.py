import httpx

from fastapi import FastAPI, HTTPException

from ai_service.tools.flask_client import get_from_flask
from ai_service.api.chat import router as chat_router


app = FastAPI(
    title="MISA AI Service",
    description="AI processing service for MISA",
    version="1.0.0"
)


app.include_router(chat_router)


@app.get("/health")
def health():

    return {
        "service": "MISA AI Service",
        "status": "running"
    }


@app.get("/health/backend")
async def backend_health():

    try:
        return await get_from_flask("/api/health")

    except httpx.HTTPError:

        raise HTTPException(
            status_code=503,
            detail="Flask backend is unavailable"
        )