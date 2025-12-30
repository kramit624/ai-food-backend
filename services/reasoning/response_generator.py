"""
Response Generator Service
Transforms analysis into natural, conversational, actionable insights
"""

from typing import List, Dict
from models.analysis_model import IngredientInsight, ConfidenceLevel
from services.reasoning.plain_language_formatter import format_plain_language_output


def generate_response(
    ingredients: List[str],
    analysis: Dict,
    intent: Dict
) -> Dict:
    """
    Generate final user-facing response from analysis
    
    This is where we transform technical analysis into
    human-friendly, actionable insights with plain language output
    
    Args:
        ingredients: List of ingredients
        analysis: Health analysis results
        intent: User intent and context
    
    Returns:
        Dict with formatted response ready for frontend
    """
    
    # Build ingredient insights
    insights = _create_ingredient_insights(
        analysis.get("key_ingredients", []),
        ingredients
    )
    
    # summary
    summary = _create_summary(
        analysis.get("bottom_line", ""),
        intent.get("primary_concern", "general health")
    )
    
    # Extract reasoning chain
    reasoning_chain = analysis.get("reasoning_chain", [])
    if not reasoning_chain:
        reasoning_chain = ["Analysis based on ingredient composition and known health impacts"]
    
    # Create actionable advice
    actionable_advice = analysis.get("actionable_advice", [])
    if not actionable_advice:
        actionable_advice = _generate_default_advice(intent)
    
    # Handle uncertainty
    uncertainty_note = None
    if analysis.get("overall_confidence") == "LOW":
        uncertainty_note = analysis.get("uncertainty_notes", "") or \
            "Some aspects of this analysis are based on limited or evolving research. Consider consulting a healthcare professional for personalized advice."
    
    # Generate plain language output
    plain_language_text = format_plain_language_output(
        ingredients=ingredients,
        insights=insights,
        summary=summary,
        reasoning_chain=reasoning_chain,
        uncertainty_note=uncertainty_note,
        actionable_advice=actionable_advice,
        user_intent=intent
    )
    
    return {
        "insights": insights,
        "summary": summary,
        "reasoning_chain": reasoning_chain,
        "uncertainty_note": uncertainty_note,
        "actionable_advice": actionable_advice,
        "confidence": analysis.get("overall_confidence", "MEDIUM"),
        "plain_language_output": plain_language_text
    }


def _create_ingredient_insights(
    key_ingredients: List[Dict],
    all_ingredients: List[str]
) -> List[IngredientInsight]:
    """
    Create structured insight objects for frontend display
    """
    
    insights = []
    
    for ing_data in key_ingredients[:5]:
        insight = IngredientInsight(
            name=ing_data.get("name", ""),
            category=_categorize_ingredient(ing_data.get("name", "")),
            health_impact=ing_data.get("context", "No specific concerns identified"),
            why_it_matters=_extract_why_matters(ing_data.get("context", "")),
            confidence=_determine_confidence(ing_data),
            concerns=_extract_concerns(ing_data.get("context", ""))
        )
        insights.append(insight)
    
    return insights


def _categorize_ingredient(ingredient_name: str) -> str:
    """
    Simple categorization of ingredients
    """
    
    ing_lower = ingredient_name.lower()
    
    if any(word in ing_lower for word in ["color", "dye", "fd&c", "yellow", "red", "blue"]):
        return "Artificial Color"
    elif any(word in ing_lower for word in ["preservative", "benzoate", "sorbate", "sulfite"]):
        return "Preservative"
    elif any(word in ing_lower for word in ["sugar", "syrup", "sweetener", "fructose", "glucose"]):
        return "Sweetener"
    elif any(word in ing_lower for word in ["oil", "fat", "palm", "hydrogenated"]):
        return "Fat/Oil"
    elif any(word in ing_lower for word in ["flour", "wheat", "grain", "starch"]):
        return "Grain/Starch"
    elif any(word in ing_lower for word in ["vitamin", "mineral", "nutrient"]):
        return "Nutrient"
    else:
        return "Other Ingredient"


def _extract_why_matters(context: str) -> str:
    """
    Extract the "why it matters" reasoning from context
    """
    
    sentences = context.split('.')
    
    for sentence in sentences:
        if any(word in sentence.lower() for word in ["because", "may", "can", "linked", "associated"]):
            return sentence.strip()
    
    return context[:150] if context else "Part of product formulation"


def _extract_concerns(context: str) -> List[str]:
    """
    Extract specific health concerns from context
    """
    
    concerns = []
    context_lower = context.lower()
    
    concern_keywords = {
        "sugar": "High sugar content",
        "sodium": "High sodium",
        "artificial": "Contains artificial additives",
        "processed": "Highly processed",
        "allergen": "Potential allergen",
        "avoid": "May need to avoid",
        "sensitive": "For sensitive individuals"
    }
    
    for keyword, concern in concern_keywords.items():
        if keyword in context_lower:
            concerns.append(concern)
    
    return concerns[:3]


def _determine_confidence(ingredient_data: Dict) -> ConfidenceLevel:
    """
    Determine confidence level for ingredient analysis
    """
    
    context = ingredient_data.get("context", "").lower()
    
    if any(word in context for word in ["uncertain", "limited", "unclear", "may", "might"]):
        return ConfidenceLevel.LOW
    elif any(word in context for word in ["proven", "established", "clearly", "research shows"]):
        return ConfidenceLevel.HIGH
    else:
        return ConfidenceLevel.MEDIUM


def _create_summary(bottom_line: str, primary_concern: str) -> str:
    """
    Create a concise, context-aware summary.
    Clean and format the bottom_line without adding redundant context.
    """
    
    if not bottom_line:
        return f"Analysis complete. Review the key ingredients below, especially in relation to {primary_concern}."
    
    # Clean up the bottom_line
    summary = bottom_line.strip()

    prefixes_to_remove = [
        "Given the user's concerns about",
        "Given your concerns about",
        "Based on your concerns about",
        "Considering your focus on",
        "## Bottom Line",
        "Bottom Line:",
    ]
    
    for prefix in prefixes_to_remove:
        if summary.startswith(prefix):

            parts = summary.split(',', 1)
            if len(parts) > 1:
                summary = parts[1].strip()
            break
    
    if ', ' in summary[-20:]:

        sentences = summary.rsplit('.', 1)
        if len(sentences) > 1:
            summary = sentences[0].strip() + '.'
    
    # Clean up punctuation issues
    summary = summary.replace('..', '.').replace(' ,', ',').replace('  ', ' ')
    summary = summary.replace(',.', '.').strip()
    
    if summary and not summary.endswith(('.', '!', '?')):
        summary += '.'
    
    return summary

def _generate_default_advice(intent: Dict) -> List[str]:
    """
    Generate default actionable advice based on intent
    """
    
    advice = []
    
    concern = intent.get("primary_concern", "")
    
    if "weight" in concern.lower():
        advice.append("Consider alternatives with fewer processed ingredients and less added sugar")
        advice.append("Check portion sizes on the label")
    elif "diabetes" in concern.lower() or "sugar" in concern.lower():
        advice.append("Monitor total sugar content including hidden sugars")
        advice.append("Look for products with fiber to help manage blood sugar")
    elif "heart" in concern.lower():
        advice.append("Watch for high sodium and saturated fat content")
        advice.append("Consider products with healthier fat profiles")
    else:
        advice.append("Compare with similar products to make an informed choice")
        advice.append("Consider your personal health goals and dietary needs")
    
    return advice


# Conversation handling
async def handle_conversation(
    user_message: str,
    ingredients: List[str],
    conversation_id: str
) -> Dict:
    """
    Handle follow-up conversational questions
    """
    
    from services.llm.groq_client import groq_client
    from services.llm.prompt_templates import CONVERSATION_PROMPT
    
    # Build context
    context = f"Ingredients being discussed: {', '.join(ingredients[:10])}"
    
    prompt = CONVERSATION_PROMPT.format(
        previous_context=context,
        user_question=user_message
    )
    
    try:
        response = groq_client.chat_completion(
            messages=[
                {"role": "system", "content": "You are a helpful food health assistant continuing a conversation."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7
        )
        
        # follow-up suggestions
        suggestions = _generate_follow_up_suggestions(user_message, ingredients)
        
        return {
            "message": response,
            "suggestions": suggestions,
            "confidence": ConfidenceLevel.MEDIUM
        }
        
    except Exception as e:
        return {
            "message": "I'm having trouble processing that question. Could you rephrase it?",
            "suggestions": ["Tell me more about a specific ingredient", "Is this product healthy?"],
            "confidence": ConfidenceLevel.LOW,
            "error": str(e)
        }


def _generate_follow_up_suggestions(user_message: str, ingredients: List[str]) -> List[str]:
    """
    Generate contextual follow-up question suggestions
    """
    
    suggestions = []
    
    # Generic suggestions
    if len(ingredients) > 0:
        suggestions.append(f"Tell me more about {ingredients[0]}")
    
    suggestions.extend([
        "Are there healthier alternatives?",
        "What should I watch out for?",
        "Is this suitable for kids?"
    ])
    
    return suggestions[:3]