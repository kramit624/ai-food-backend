from fastapi import APIRouter, HTTPException
from typing import Optional
import uuid
from datetime import datetime

from models.analysis_model import (
    AnalysisRequest,
    AnalysisResponse,
    ConversationRequest,
    ConversationResponse,
    ConfidenceLevel
)


from services.processing.text_parser import parse_ingredient_text
from services.reasoning.intent_detector import detect_user_intent
from services.reasoning.health_analyzer import analyze_health_impact
from services.reasoning.response_generator import generate_response
from services.llm.analysis_pipeline import run_ingredient_analysis
from services.reasoning.plain_language_formatter import format_plain_language_output

router = APIRouter(prefix="/api/analyze", tags=["Ingredient Analysis"])


@router.post("/text", response_model=AnalysisResponse)
async def analyze_text_ingredients(request: AnalysisRequest):
    try:
        # Parse ingredients
        ingredients = parse_ingredient_text(request.content)

        if not ingredients:
            raise HTTPException(status_code=400, detail="No ingredients found in text")

        result = run_ingredient_analysis(
            ingredients=ingredients,
            user_context=request.user_context
        )

        return AnalysisResponse(
            analysis_id=result["analysis_id"],
            detected_intent=result["intent"].get("context", "General health assessment"),
            ingredients=result["ingredients"],
            insights=result["response"]["insights"],
            summary=result["response"]["summary"],
            reasoning_chain=result["response"]["reasoning_chain"],
            uncertainty_note=result["response"].get("uncertainty_note"),
            actionable_advice=result["response"]["actionable_advice"],
            plain_language_output=result["plain_language_output"],
            timestamp=result["timestamp"]
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")



@router.post("/conversation", response_model=ConversationResponse)
async def continue_conversation(request: ConversationRequest):
    try:
        from services.reasoning.response_generator import handle_conversation

        conversation_id = request.conversation_id or str(uuid.uuid4())

        #  handle_conversation
        response = await handle_conversation(
            user_message=request.user_message,
            ingredients=request.ingredients,
            conversation_id=conversation_id
        )

        return ConversationResponse(
            conversation_id=conversation_id,
            response=response["message"],
            follow_up_suggestions=response.get("suggestions", []),
            confidence=response.get("confidence", ConfidenceLevel.MEDIUM)
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Conversation failed: {str(e)}")


@router.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "ingredient-analysis",
        "timestamp": datetime.utcnow()
    }
