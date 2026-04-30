from pymongo import MongoClient
from pymongo.errors import PyMongoError

from config import Config


class MongoConnection:
    """Simple singleton-style Mongo connection manager."""

    _client = None
    _db = None

    @classmethod
    def get_db(cls):
        if cls._db is None:
            try:
                cls._client = MongoClient(Config.MONGO_URI)
                cls._db = cls._client[Config.DB_NAME]
            except PyMongoError as exc:
                raise RuntimeError(f"Failed to connect MongoDB: {exc}") from exc
        return cls._db
