from fastapi import APIRouter, Depends, HTTPException
from models.conversations import get_conversations_by_user
from database.mongo import db
from utils.jwt_auth import get_current_user

conversations_collection = db["conversations"]
messages_collection = db["messages"]


router = APIRouter(prefix="/api/conversations", tags=["Conversations"])

@router.get("")
def list_conversations(user=Depends(get_current_user)):
    return get_conversations_by_user(user["email"])


@router.delete("/{conversation_id}")
def delete_conversation(conversation_id: str, user=Depends(get_current_user)):
    """
    Delete a conversation and all its messages
    """
    try:
        # Check if conversation exists and belongs to user
        conversation = conversations_collection.find_one({
            "conversation_id": conversation_id,
            "user_id": user["email"]
        })
        
        if not conversation:
            raise HTTPException(status_code=404, detail="Conversation not found")
        
        # Delete all messages in the conversation
        messages_collection.delete_many({"conversation_id": conversation_id})
        
        # Delete the conversation
        conversations_collection.delete_one({"conversation_id": conversation_id})
        
        return {"message": "Conversation deleted successfully"}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete conversation: {str(e)}")