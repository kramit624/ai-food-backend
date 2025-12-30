import uuid
from datetime import datetime

from services.processing.text_parser import parse_ingredient_text
from services.reasoning.intent_detector import detect_user_intent
from services.reasoning.health_analyzer import analyze_health_impact
from services.reasoning.response_generator import generate_response
from services.reasoning.plain_language_formatter import format_plain_language_output

def run_ingredient_analysis(
    ingredients: list,
    user_context: str | None = None
) -> dict:
    """
    Core ingredient analysis brain
    Used by BOTH /api/analyze/text AND /api/chat
    """


    #  Detect intent
    intent = detect_user_intent(
        user_input=user_context or "general health check",
        ingredients=ingredients
    )

    #  Health analysis
    analysis_result = analyze_health_impact(
        ingredients=ingredients,
        user_intent=intent
    )

    #  Structured response
    response = generate_response(
        ingredients=ingredients,
        analysis=analysis_result,
        intent=intent
    )

    #  Plain language
    plain_language_output = format_plain_language_output(
        ingredients=ingredients,
        insights=response["insights"],
        summary=response["summary"],
        reasoning_chain=response["reasoning_chain"],
        uncertainty_note=response.get("uncertainty_note"),
        actionable_advice=response["actionable_advice"],
        user_intent=intent
    )

    return {
        "analysis_id": str(uuid.uuid4()),
        "intent": intent,
        "ingredients": ingredients,
        "response": response,
        "plain_language_output": plain_language_output,
        "timestamp": datetime.utcnow()
    }


