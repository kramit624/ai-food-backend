"""
Health Analysis Service
Core reasoning engine that analyzes health implications of ingredients
"""

import json
from typing import List, Dict
from services.llm.groq_client import groq_client
from services.llm.prompt_templates import HEALTH_ANALYSIS_PROMPT, create_analysis_prompt

def analyze_health_impact(
    ingredients: List[str],
    user_intent: Dict
) -> Dict:
    """
    Analyze health implications of ingredients based on user's intent
    
    This is the CORE AI reasoning - where we generate insights,
    not just dump data
    
    Args:
        ingredients: List of ingredient names
        user_intent: Detected user intent and concerns
    
    Returns:
        Dict with analysis results, reasoning, and confidence levels
    """
    
    # Build context-aware prompt
    analysis_prompt = create_analysis_prompt(
        ingredients=ingredients,
        user_context=user_intent.get("context", "")
    )
    
    # Add specific focus areas from intent
    if user_intent.get("suggested_focus"):
        focus_text = ", ".join(user_intent["suggested_focus"])
        analysis_prompt += f"\n\nPay special attention to: {focus_text}"
    
    # Add dietary restrictions
    if user_intent.get("dietary_restrictions"):
        restrictions = ", ".join(user_intent["dietary_restrictions"])
        analysis_prompt += f"\n\nDietary context: User follows {restrictions} diet"
    
    try:
        # Get AI analysis
        response = groq_client.chat_completion(
            messages=[
                {"role": "system", "content": HEALTH_ANALYSIS_PROMPT},
                {"role": "user", "content": analysis_prompt}
            ],
            temperature=0.5
        )
        
        # Parse the response into structured format
        analysis_result = _parse_analysis_response(response, ingredients)
        
        # Add confidence scores
        analysis_result = _calculate_confidence_levels(analysis_result)
        
        return analysis_result
        
    except Exception as e:
        print(f"Health analysis error: {e}")
        return _fallback_analysis(ingredients)


def _parse_analysis_response(response: str, ingredients: List[str]) -> Dict:
    """
    Parse the LLM's analysis into structured format
    """
    
    # Initialize structure
    analysis = {
        "bottom_line": "",
        "key_ingredients": [],
        "reasoning_chain": [],
        "tradeoffs": "",
        "uncertainty_notes": "",
        "actionable_advice": [],
        "raw_response": response
    }
    
    # Extract sections from response
    sections = {
        "bottom_line": ["## Bottom Line", "## Key Takeaway"],
        "key_ingredients": ["## Key Ingredients", "## Ingredients to Know"],
        "reasoning": ["## The Reasoning", "## Analysis", "## Why This Matters"],
        "tradeoffs": ["## Tradeoffs", "## Context"],
        "uncertainty": ["## Uncertainty", "## What We Don't Know"],
        "advice": ["## Actionable Advice", "## Recommendations", "## What to Do"]
    }
    
    lines = response.split('\n')
    current_section = None
    
    for line in lines:
        line = line.strip()
        
        # Check if line is a section header
        for section_key, headers in sections.items():
            if any(header in line for header in headers):
                current_section = section_key
                break
        
        # Add content to current section
        if current_section and line and not line.startswith('#'):
            if current_section == "bottom_line" and not analysis["bottom_line"]:
                analysis["bottom_line"] = line
            elif current_section == "reasoning":
                if line.startswith('-') or line.startswith('•'):
                    analysis["reasoning_chain"].append(line.lstrip('-•').strip())
            elif current_section == "advice":
                if line.startswith('-') or line.startswith('•') or line[0].isdigit():
                    analysis["actionable_advice"].append(line.lstrip('-•0123456789.').strip())
    
    # Extract key ingredients information
    analysis["key_ingredients"] = _extract_ingredient_insights(response, ingredients)
    
    return analysis


def _extract_ingredient_insights(response: str, ingredients: List[str]) -> List[Dict]:
    """
    Extract individual ingredient insights from response
    """
    insights = []
    
    # Look for ingredient mentions in the response
    response_lower = response.lower()
    
    for ingredient in ingredients[:5]:
        if ingredient.lower() in response_lower:
            # Find the context around this ingredient
            sentences = response.split('.')
            relevant_sentences = [
                s.strip() for s in sentences 
                if ingredient.lower() in s.lower()
            ]
            
            if relevant_sentences:
                insight = {
                    "name": ingredient,
                    "mentioned": True,
                    "context": " ".join(relevant_sentences[:2])
                }
                insights.append(insight)
    
    return insights


def _calculate_confidence_levels(analysis: Dict) -> Dict:
    """
    Assign confidence levels to different parts of the analysis
    based on the certainty expressed in the response
    """
    
    response_text = analysis.get("raw_response", "").lower()
    
    # Keywords that indicate different confidence levels
    high_confidence = ["well-established", "proven", "clearly", "definitively", "research shows"]
    medium_confidence = ["generally", "typically", "often", "may", "can"]
    low_confidence = ["uncertain", "limited research", "conflicting", "unclear", "might"]
    
    # Count confidence indicators
    high_count = sum(1 for word in high_confidence if word in response_text)
    medium_count = sum(1 for word in medium_confidence if word in response_text)
    low_count = sum(1 for word in low_confidence if word in response_text)
    
    # Determine overall confidence
    if low_count > high_count:
        overall_confidence = "LOW"
    elif high_count > medium_count:
        overall_confidence = "HIGH"
    else:
        overall_confidence = "MEDIUM"
    
    analysis["overall_confidence"] = overall_confidence
    analysis["confidence_indicators"] = {
        "high": high_count,
        "medium": medium_count,
        "low": low_count
    }
    
    return analysis


def _fallback_analysis(ingredients: List[str]) -> Dict:
    """
    Fallback analysis when AI fails
    """
    return {
        "bottom_line": "Analysis temporarily unavailable. Showing basic ingredient list.",
        "key_ingredients": [{"name": ing, "mentioned": True} for ing in ingredients[:5]],
        "reasoning_chain": ["AI analysis unavailable"],
        "tradeoffs": "",
        "uncertainty_notes": "Unable to complete full analysis at this time.",
        "actionable_advice": ["Review ingredients manually", "Consult product labels"],
        "overall_confidence": "LOW",
        "raw_response": ""
    }


# Analyze specific ingredient in detail
def analyze_single_ingredient(
    ingredient_name: str,
    user_context: str = ""
) -> Dict:
    """
    Deep dive analysis of a single ingredient
    Useful for follow-up questions
    """
    
    prompt = f"""Provide a detailed analysis of this ingredient: {ingredient_name}

{f"User context: {user_context}" if user_context else ""}

Cover:
1. What it is (common name and purpose)
2. Health implications (benefits and concerns)
3. Who should avoid it
4. Scientific consensus
5. Confidence level in the research

Be specific and practical."""
    
    try:
        response = groq_client.chat_completion(
            messages=[
                {"role": "system", "content": HEALTH_ANALYSIS_PROMPT},
                {"role": "user", "content": prompt}
            ],
            temperature=0.4
        )
        
        return {
            "ingredient": ingredient_name,
            "analysis": response,
            "confidence": "MEDIUM"
        }
        
    except Exception as e:
        return {
            "ingredient": ingredient_name,
            "analysis": f"Unable to analyze {ingredient_name} at this time.",
            "confidence": "LOW",
            "error": str(e)
        }