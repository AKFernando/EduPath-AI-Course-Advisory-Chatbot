from pymongo.errors import PyMongoError

from database.db import MongoConnection


class FAQRepository:
    def __init__(self):
        self.collection = MongoConnection.get_db()["faqs"]

    def get_all(self):
        try:
            return list(self.collection.find().sort("intent", 1))
        except PyMongoError:
            return []

    def get_by_intent(self, intent):
        try:
            return list(self.collection.find({"intent": intent}))
        except PyMongoError:
            return []

    def create(self, faq_data):
        try:
            return self.collection.insert_one(faq_data).inserted_id
        except PyMongoError:
            return None

    def update(self, faq_id, faq_data):
        try:
            return self.collection.update_one({"_id": faq_id}, {"$set": faq_data})
        except PyMongoError:
            return None

    def delete(self, faq_id):
        try:
            return self.collection.delete_one({"_id": faq_id})
        except PyMongoError:
            return None
