from datetime import datetime

from pymongo.errors import PyMongoError

from database.db import MongoConnection


class UnknownRepository:
    def __init__(self):
        self.collection = MongoConnection.get_db()["unknown_questions"]

    def save_question(self, question, confidence):
        try:
            self.collection.insert_one(
                {
                    "question": question,
                    "confidence": confidence,
                    "status": "pending",
                    "created_at": datetime.utcnow(),
                }
            )
        except PyMongoError:
            return None
        return True

    def get_all(self):
        try:
            return list(self.collection.find().sort("created_at", -1))
        except PyMongoError:
            return []

    def mark_trained(self, question_id):
        try:
            return self.collection.update_one(
                {"_id": question_id},
                {"$set": {"status": "trained", "trained_at": datetime.utcnow()}},
            )
        except PyMongoError:
            return None
