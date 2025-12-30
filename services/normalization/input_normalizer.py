from models.analysis_model import ConversationRequest

DEFAULT_CONTEXT = "General health and daily consumption"

def normalize_conversation_input(req: ConversationRequest):
    message = req.user_message

    if not message or message.strip() == "":
        message = DEFAULT_CONTEXT

    return {
        "user_message": message,
        "ingredients": req.ingredients or []
    }


