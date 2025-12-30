from database.mongo import db
from datetime import datetime

users_collection = db["users"]

users_collection.create_index("email", unique=True)

def get_user_by_email(email: str):
    return users_collection.find_one({"email": email})

def create_user(name, email, hashed_password):
    users_collection.insert_one({
        "name": name,
        "email": email,
        "password": hashed_password,
        "created_at": datetime.utcnow()
    })
