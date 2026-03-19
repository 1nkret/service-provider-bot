from motor.motor_asyncio import AsyncIOMotorClient

from app.core.env_data import MONGO_URI

_client = AsyncIOMotorClient(MONGO_URI)
db = _client.service_provider_bot
