import os
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI")


if not MONGO_URI:
    raise RuntimeError("MONGO_URI is missing")

client = MongoClient(MONGO_URI)

def ping_db():
    try:
        client.admin.command("ping")
        return True
    except Exception as e:
        print("MongoDB error:", e)
        return False

db = client["food_ai_db"]
