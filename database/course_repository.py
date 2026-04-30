from pymongo.errors import PyMongoError

from database.db import MongoConnection


class CourseRepository:
    def __init__(self):
        self.collection = MongoConnection.get_db()["courses"]

    def get_all(self):
        try:
            return list(self.collection.find().sort("name", 1))
        except PyMongoError:
            return []

    def create(self, course_data):
        try:
            return self.collection.insert_one(course_data).inserted_id
        except PyMongoError:
            return None

    def update(self, course_id, course_data):
        try:
            return self.collection.update_one({"_id": course_id}, {"$set": course_data})
        except PyMongoError:
            return None

    def delete(self, course_id):
        try:
            return self.collection.delete_one({"_id": course_id})
        except PyMongoError:
            return None
