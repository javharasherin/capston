from motor.motor_asyncio import AsyncIOMotorClient # pyright: ignore[reportMissingImports]
from app.core.config import settings

class MongoDB:
    client: AsyncIOMotorClient = None
    db = None

db = MongoDB()

async def connect_to_mongo():
    db.client = AsyncIOMotorClient(settings.MONGODB_URL)
    db.db = db.client[settings.MONGODB_DB_NAME]
    
async def close_mongo_connection():
    if db.client:
        db.client.close()

async def get_database():
    return db.db