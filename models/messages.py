from database.mongo import db
from datetime import datetime

messages_collection = db["messages"]

messages_collection.create_index("conversation_id")
messages_collection.create_index(
    [("conversation_id", 1), ("timestamp", 1)]
)


def create_message(
    conversation_id: str,
    role: str,
    content: str,
    user_id: str = None,
    ingredients: list = None,
    confidence: str = None
):
    message = {
        "conversation_id": conversation_id,
        "user_id": user_id,
        "role": role,
        "content": content,
        "ingredients": ingredients,
        "confidence": confidence,
        "timestamp": datetime.utcnow()
    }

    messages_collection.insert_one(message)


def get_messages_by_conversation(conversation_id: str):
    return list(
        messages_collection.find(
            {"conversation_id": conversation_id},
            {"_id": 0}
        ).sort("timestamp", 1)
    )


def get_last_ingredients(conversation_id: str):
    msg = messages_collection.find_one(
        {
            "conversation_id": conversation_id,
            "ingredients": {"$exists": True, "$ne": []}
        },
        sort=[("created_at", -1)]
    )
    return msg["ingredients"] if msg else []

def get_conversation_messages(conversation_id: str):
    """
    Returns messages in chronological order:
    [
      { "role": "user", "content": "..." },
      { "role": "assistant", "content": "..." }
    ]
    """

def get_conversation_history(conversation_id: str):
    messages = list(
        messages_collection.find(
            {"conversation_id": conversation_id},
            {"_id": 0, "role": 1, "content": 1}
        ).sort("created_at", 1)
    )

    return messages or []
