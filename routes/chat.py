from fastapi import APIRouter, Depends
from models.analysis_model import ConversationRequest
from models.conversations import (
    create_conversation,
    update_conversation_timestamp
)
from models.messages import (
    create_message,
    get_last_ingredients,
    get_conversation_messages,
    get_conversation_history
)
from services.llm.analysis_pipeline import run_ingredient_analysis
from services.llm.groq_client import groq_client
from services.normalization.input_normalizer import normalize_conversation_input
from utils.jwt_auth import get_current_user
from groq import Groq
client = Groq()
router = APIRouter(prefix="/api/chat", tags=["Chat"])


@router.post("")
def chat(req: ConversationRequest, user=Depends(get_current_user)):
    user_id = user["email"]

    # Normalize input
    normalized = normalize_conversation_input(req)
    user_message = normalized["user_message"]
    ingredients = normalized["ingredients"]

    # Create or continue conversation
    if not req.conversation_id:
        conversation_id = create_conversation(
            user_id=user_id,
            title=user_message[:40],
            input_type="text"
        )
        is_first_message = True
    else:
        conversation_id = req.conversation_id
        update_conversation_timestamp(conversation_id)
        is_first_message = False

    # Restore ingredients if missing
    if not ingredients:
        ingredients = get_last_ingredients(conversation_id)

    # Save USER message
    create_message(
        conversation_id=conversation_id,
        role="user",
        content=user_message,
        user_id=user_id,
        ingredients=ingredients
    )


    if is_first_message:
        if not ingredients:
            return {
                "conversation_id": conversation_id,
                "response": "Please share ingredient details so I can help."
            }

        result = run_ingredient_analysis(
            ingredients=ingredients,
            user_context=user_message
        )
        ai_text = result["plain_language_output"]

    else:

        history = get_conversation_messages(conversation_id)

        messages = [
            {
            "role": "system",
            "content": (
                "You are a medical and nutrition advisor.\n\n"
                "The user has already received a detailed ingredient analysis earlier.\n"
                "Now they are asking a follow-up question.\n\n"
                "Instructions:\n"
                "- Use the previous conversation and assistant responses as context\n"
                "- Answer the user's current question clearly and politely\n"
                "- Adapt your response based on the user's query type "
                "(e.g., concern, reassurance, avoidance, frequency, safety)\n"
                "- Keep the answer concise (2–4 sentences)\n"
                "- Do NOT repeat the full ingredient analysis\n"
                "- Do NOT list ingredients again unless explicitly asked\n"
                "- Do NOT give medical diagnosis or prescriptions\n"
                "- You may give general health and nutrition guidance\n"
                "- Sound calm, supportive, and practical"
            )
        }

        ]

        history = get_conversation_history(conversation_id) or []
        for msg in history:
            messages.append({
                "role": msg["role"],
                "content": msg["content"]
            })

        messages.append({
            "role": "user",
            "content": user_message
        })

        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=messages,
            temperature=0.4,
            max_tokens=300
        )

        ai_text = completion.choices[0].message.content.strip()

    create_message(
        conversation_id=conversation_id,
        role="assistant",
        content=ai_text
    )

    return {
        "conversation_id": conversation_id,
        "response": ai_text
    }
