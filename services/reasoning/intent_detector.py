"""
Intent Detection Service
Infers what the user cares about without explicit forms or filters
"""

import json
from typing import List, Dict
from services.llm.groq_client import groq_client
from services.llm.prompt_templates import INTENT_DETECTION_PROMPT

def detect_user_intent(
    user_input: str,
    ingredients: List[str] = None
) -> Dict:
    """
    Detect user's health concerns and intent from their input
    
    This is a key AI-native feature: inferring intent instead of
    asking users to fill forms or select filters
    
    Args:
        user_input: User's message or context
        ingredients: Optional list of ingredients for context
    
    Returns:
        Dict with detected intent, concerns, and focus areas
    """
    
    # Build the prompt
    user_prompt = f"User says: '{user_input}'"
    
    if ingredients:
        user_prompt += f"\n\nThey are looking at a product with ingredients: {', '.join(ingredients[:10])}"
    
    user_prompt += "\n\nWhat do they care about? Infer their intent and concerns."
    
    try:
        # Call LLM for intent detection - note: groq_client methods are NOT async
        response = groq_client.chat_completion(
            messages=[
                {"role": "system", "content": INTENT_DETECTION_PROMPT},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.3  # Lower temperature for more consistent intent detection
        )
        
        # Try to parse JSON response
        try:
            intent_data = json.loads(response)
        except json.JSONDecodeError:
            # If LLM didn't return valid JSON, extract manually
            intent_data = _extract_intent_from_text(response)
        
        # Validate and structure the response
        structured_intent = {
            "primary_concern": intent_data.get("primary_concern", "general health"),
            "dietary_restrictions": intent_data.get("dietary_restrictions", []),
            "sensitivity_level": intent_data.get("sensitivity_level", "medium"),
            "context": intent_data.get("context", user_input),
            "suggested_focus": intent_data.get("suggested_focus", ["overall health impact"]),
            "raw_input": user_input
        }
        
        return structured_intent
        
    except Exception as e:
        print(f"Intent detection error: {e}")
        return _fallback_intent(user_input)


def _extract_intent_from_text(text: str) -> Dict:
    """
    Extract intent information from non-JSON response
    Fallback parser when LLM doesn't return structured JSON
    """
    
    intent = {
        "primary_concern": "general health",
        "dietary_restrictions": [],
        "sensitivity_level": "medium",
        "context": text[:200],
        "suggested_focus": []
    }
    

    text_lower = text.lower()
    
    # Detect common concerns
    if any(word in text_lower for word in ["diabetes", "blood sugar", "glucose"]):
        intent["primary_concern"] = "blood sugar management"
        intent["suggested_focus"].append("sugar content")
    
    if any(word in text_lower for word in ["weight", "calories", "diet", "lose"]):
        intent["primary_concern"] = "weight management"
        intent["suggested_focus"].extend(["calories", "processed ingredients"])
    
    if any(word in text_lower for word in ["heart", "cholesterol", "cardiovascular"]):
        intent["primary_concern"] = "heart health"
        intent["suggested_focus"].extend(["saturated fat", "sodium"])
    
    if any(word in text_lower for word in ["allergy", "allergic", "sensitive"]):
        intent["sensitivity_level"] = "high"
        intent["suggested_focus"].append("allergens")
    
    # Detect dietary restrictions
    if "vegan" in text_lower:
        intent["dietary_restrictions"].append("vegan")
    if "vegetarian" in text_lower:
        intent["dietary_restrictions"].append("vegetarian")
    if "gluten" in text_lower:
        intent["dietary_restrictions"].append("gluten-free")
    if "keto" in text_lower:
        intent["dietary_restrictions"].append("keto")
    
    return intent


def _fallback_intent(user_input: str) -> Dict:
    """
    Absolute fallback when everything else fails
    """
    return {
        "primary_concern": "general health assessment",
        "dietary_restrictions": [],
        "sensitivity_level": "medium",
        "context": f"User wants to understand: {user_input}",
        "suggested_focus": ["overall health impact", "key ingredients"],
        "raw_input": user_input
    }


# Helper function to enhance intent with conversation history
def refine_intent_with_history(
    current_input: str,
    conversation_history: List[Dict],
    current_intent: Dict
) -> Dict:
    """
    Use conversation history to refine intent understanding
    Useful for multi-turn conversations
    """
    
    if not conversation_history:
        return current_intent
    
    # Build context from history
    history_summary = "\n".join([
        f"{msg['role']}: {msg['content'][:100]}" 
        for msg in conversation_history[-3:]
    ])
    
    prompt = f"""Previous conversation:
{history_summary}

Current user input: {current_input}

Based on the conversation history, has the user's intent or focus changed?
Return updated intent in JSON format."""
    
    try:
        response = groq_client.chat_completion(
            messages=[
                {"role": "system", "content": INTENT_DETECTION_PROMPT},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3
        )
        
        refined_intent = json.loads(response)
        return refined_intent
        
    except Exception:
        return current_intent