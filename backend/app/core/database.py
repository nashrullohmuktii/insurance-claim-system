from beanie import init_beanie
from motor.motor_asyncio import AsyncIOMotorClient

from app.core.config import settings


_client: AsyncIOMotorClient | None = None


async def init_db(models: list) -> None:
    global _client
    _client = AsyncIOMotorClient(settings.MONGODB_URL)
    await init_beanie(
        database=_client[settings.MONGODB_DB_NAME],
        document_models=models,
    )


async def close_db() -> None:
    global _client
    if _client is not None:
        _client.close()
        _client = None
