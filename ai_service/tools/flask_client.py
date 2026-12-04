import httpx

from ai_service.config import FLASK_BASE_URL


async def get_from_flask(endpoint, params=None):
    async with httpx.AsyncClient(
        base_url=FLASK_BASE_URL,
        timeout=10.0
    ) as client:

        response = await client.get(
            endpoint,
            params=params
        )

        response.raise_for_status()

        return response.json()