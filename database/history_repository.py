from datetime import datetime

from pymongo.errors import PyMongoError

from database.db import MongoConnection


class HistoryRepository:
    def __init__(self):
        self.collection = MongoConnection.get_db()["chat_history"]

    def save_chat(self, user_message, bot_response, intent, confidence, emotion):
        try:
            self.collection.insert_one(
                {
                    "user_message": user_message,
                    "bot_response": bot_response,
                    "detected_intent": intent,
                    "confidence_score": confidence,
                    "emotion": emotion,
                    "timestamp": datetime.utcnow(),
                }
            )
        except PyMongoError:
            return None
        return True

    def total_messages(self):
        try:
            return self.collection.count_documents({})
        except PyMongoError:
            return 0
