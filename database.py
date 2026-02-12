from motor.motor_asyncio import AsyncIOMotorClient
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError
from config import settings
import logging
import certifi

logger = logging.getLogger(__name__)


class MongoDB:
    client: AsyncIOMotorClient = None
    database = None
    is_connected: bool = False


mongodb = MongoDB()


async def connect_to_mongo():
    try:
        logger.info(f"Attempting to connect to MongoDB at: {settings.MONGODB_URL}")
        logger.info(f"Target database: {settings.MONGODB_DATABASE}")

        mongodb.client = AsyncIOMotorClient(
            settings.MONGODB_URL,
            serverSelectionTimeoutMS=10000,
            connectTimeoutMS=10000,
            socketTimeoutMS=10000,
            tls=True,
            tlsCAFile=certifi.where(),  # SSL FIX
        )

        await mongodb.client.admin.command("ping")
        logger.info("✓ MongoDB server ping successful")

        mongodb.database = mongodb.client[settings.MONGODB_DATABASE]

        mongodb.is_connected = True
        logger.info("✓ MongoDB connection established successfully")

    except ServerSelectionTimeoutError as e:
        logger.error(f"✗ Server selection timeout: {e}")
        mongodb.is_connected = False
        raise
    except ConnectionFailure as e:
        logger.error(f"✗ Connection failure: {e}")
        mongodb.is_connected = False
        raise
    except Exception as e:
        logger.error(f"✗ Unexpected error connecting to MongoDB: {e}")
        mongodb.is_connected = False
        raise


async def close_mongo_connection():
    if mongodb.client:
        mongodb.client.close()
        mongodb.is_connected = False
        logger.info("✓ MongoDB connection closed")


def get_database():
    if not mongodb.is_connected or mongodb.database is None:
        raise ConnectionError("Database is not connected.")
    return mongodb.database


def get_client():
    if not mongodb.is_connected or mongodb.client is None:
        raise ConnectionError("MongoDB client is not connected.")
    return mongodb.client


async def test_connection():
    try:
        if not mongodb.is_connected:
            return {"connected": False, "error": "Not connected"}

        await mongodb.client.admin.command("ping")

        return {
            "connected": True,
            "database": settings.MONGODB_DATABASE,
        }

    except Exception as e:
        return {
            "connected": False,
            "error": str(e),
        }
