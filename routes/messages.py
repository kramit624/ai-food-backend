from fastapi import APIRouter, Depends
from models.messages import get_messages_by_conversation
from utils.jwt_auth import get_current_user

router = APIRouter(prefix="/api/messages", tags=["Messages"])

@router.get("/{conversation_id}")
def get_messages(conversation_id: str, user=Depends(get_current_user)):
    return get_messages_by_conversation(conversation_id)
