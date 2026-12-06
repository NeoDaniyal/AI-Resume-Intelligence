import logging
from pymongo import MongoClient
from pymongo.database import Database
from pymongo.errors import ConnectionFailure, PyMongoError
from app.config import MONGODB_URL, DATABASE_NAME

logger = logging.getLogger(__name__)

client: MongoClient | None = None
db: Database | None = None


def connect_to_mongodb() -> Database:
    """Establish a pooled MongoDB connection and verify reachability."""
    global client, db
    if db is not None:
        return db

    try:
        client = MongoClient(
            MONGODB_URL,
            serverSelectionTimeoutMS=5000,
            maxPoolSize=50,
            retryWrites=True,
        )
        client.admin.command("ping")
        db = client[DATABASE_NAME]
        logger.info("Connected to MongoDB database: %s", DATABASE_NAME)
        return db
    except (ConnectionFailure, PyMongoError) as exc:
        logger.error("Could not connect to MongoDB: %s", exc)
        client = None
        db = None
        raise


def close_mongodb_connection() -> None:
    """Close the active MongoDB client and reset module state."""
    global client, db
    if client is not None:
        client.close()
        client = None
        db = None
        logger.info("MongoDB connection closed.")


def get_database() -> Database:
    """Return the active database instance, connecting lazily if needed."""
    if db is None:
        return connect_to_mongodb()
    return db