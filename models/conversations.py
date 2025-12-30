from database.mongo import db
from datetime import datetime
import uuid

from fastapi import APIRouter, Depends, HTTPException
from utils.jwt_auth import get_current_user

conversations_collection = db["conversations"]


conversations_collection.create_index("conversation_id", unique=True)
conversations_collection.create_index(
    [("user_id", 1), ("updated_at", -1)]
)


def create_conversation(user_id: str, title: str, input_type: str):
    conversation_id = f"c_{uuid.uuid4().hex[:8]}"

    conversation = {
        "conversation_id": conversation_id,
        "user_id": user_id,
        "title": title,
        "input_type": input_type,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }

    conversations_collection.insert_one(conversation)
    return conversation_id


def get_conversations_by_user(user_id: str):
    return list(
        conversations_collection.find(
            {"user_id": user_id},
            {"_id": 0}
        ).sort("updated_at", -1)
    )


def update_conversation_timestamp(conversation_id: str):
    conversations_collection.update_one(
        {"conversation_id": conversation_id},
        {"$set": {"updated_at": datetime.utcnow()}}
    )

