import os


class Config:
    """Application configuration values."""

    SECRET_KEY = os.environ.get("SECRET_KEY", "edupath-dev-secret-key")
    MONGO_URI = os.environ.get("MONGO_URI", "mongodb://localhost:27017/")
    DB_NAME = "edupath_ai_db"
