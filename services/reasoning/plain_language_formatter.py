"""
Plain Language Output Formatter
Transforms technical analysis into conversational, easy-to-understand language
"""

from typing import Dict, List
from models.analysis_model import IngredientInsight, ConfidenceLevel

def format_plain_language_output(
    ingredients: List[str],
    insights: List[IngredientInsight],
    summary: str,
    reasoning_chain: List[str],
    uncertainty_note: str,
    actionable_advice: List[str],
    user_intent: Dict
) -> str:
    """
    Convert technical analysis into plain, conversational language
    
    Args:
        ingredients: List of ingredient names
        insights: Structured ingredient insights
        summary: Technical summary
        reasoning_chain: Analysis reasoning
        uncertainty_note: Uncertainty information
        actionable_advice: Action items
        user_intent: User's concerns and context
    
    Returns:
        Conversational, plain language explanation
    """
    
    output_parts = []
    
    # Friendly Opening
    opening = _create_friendly_opening(user_intent, len(ingredients))
    output_parts.append(opening)
    
    # Bottom Line
    bottom_line = _format_bottom_line(summary, user_intent)
    output_parts.append(f"\n\n**Here's the bottom line:** {bottom_line}")
    
    # Key Things to Know
    if insights:
        key_points = _format_key_insights(insights, user_intent)
        output_parts.append(f"\n\n**What you should know:**\n{key_points}")
    
    # Why This Matters
    if insights:
        reasoning = _format_reasoning_from_insights(insights, user_intent)
        output_parts.append(f"\n\n**Why this matters:**\n{reasoning}")
    
    # Uncertainty/Honesty
    if uncertainty_note:
        honesty = _format_uncertainty(uncertainty_note)
        output_parts.append(f"\n\n**To be honest:**\n{honesty}")
    
    # What You Can Do
    if actionable_advice:
        actions = _format_actionable_advice(actionable_advice)
        output_parts.append(f"\n\n**What you can do:**\n{actions}")
    
    # Friendly Closing
    closing = _create_friendly_closing()
    output_parts.append(f"\n\n{closing}")
    
    return "".join(output_parts)


def _create_friendly_opening(user_intent: Dict, ingredient_count: int) -> str:
    """Create a warm, personalized opening"""
    
    concern = user_intent.get("primary_concern", "").lower()
    context = user_intent.get("context", "").lower()
    raw_input = user_intent.get("raw_input", "").lower()
    
    # Combine all context for better matching
    full_context = f"{concern} {context} {raw_input}"
    
    # Check in priority order
    if "diabetes" in full_context or "blood sugar" in full_context or "glucose" in full_context:
        return f"I looked at these {ingredient_count} ingredients with your blood sugar management in mind."
    elif "kid" in full_context or "child" in full_context or "toddler" in full_context or "baby" in full_context:
        return f"I reviewed these {ingredient_count} ingredients with children's health in mind."
    elif "heart" in full_context or "cholesterol" in full_context or "cardiovascular" in full_context:
        return f"I analyzed these {ingredient_count} ingredients focusing on heart health."
    elif "allergy" in full_context or "allergic" in full_context or "sensitive" in full_context:
        return f"I checked these {ingredient_count} ingredients carefully for potential allergens."
    elif "pregnant" in full_context or "pregnancy" in full_context or "expecting" in full_context:
        return f"I reviewed these {ingredient_count} ingredients with pregnancy safety in mind."
    elif "vegan" in full_context:
        return f"I checked these {ingredient_count} ingredients to see if they're vegan-friendly."
    elif "keto" in full_context or "low carb" in full_context:
        return f"I analyzed these {ingredient_count} ingredients from a low-carb perspective."
    elif "weight" in full_context and ("lose" in full_context or "management" in full_context or "gain" in full_context):
        return f"I checked these {ingredient_count} ingredients thinking about your weight goals."
    else:
        return f"I took a look at these {ingredient_count} ingredients for you."


def _format_bottom_line(summary: str, user_intent: Dict) -> str:
    """
    Convert technical summary into neutral, user-respecting language.
    Clean up markdown headers and formatting artifacts.
    """
    plain = summary
    
    # Remove markdown headers
    plain = plain.split('\n')[0] if '\n' in plain else plain
    if plain.startswith('#'):
        plain = plain.lstrip('#').strip()
    
    # Remove explicit goal-based phrases
    forbidden_phrases = [
        "Given your focus on weight management",
        "Given your focus on",
        "For your weight management",
        "pay attention to the key ingredients highlighted",
        "## Bottom Line",
        "## Key Ingredients",
        "Bottom Line",
        "Given the ingredients"
    ]
    
    for phrase in forbidden_phrases:
        plain = plain.replace(phrase, "")
    
    # Clean up leftover punctuation
    plain = plain.replace(" ,", ",").replace("  ", " ").strip()
    plain = plain.replace(" .", ".").replace("..", ".")
    
    if plain and not plain.endswith(('.', '!', '?')):
        plain += "."
    
    return plain


def _format_key_insights(insights: List[IngredientInsight], user_intent: Dict) -> str:
    """
    Generate ingredient-specific friendly explanations.
    Creates NEW contextual text instead of relying on malformed upstream data.
    """
    formatted_insights = []
    concern = user_intent.get("primary_concern", "").lower()
    context = user_intent.get("context", "").lower()
    full_context = f"{concern} {context}"
    
    for idx, insight in enumerate(insights[:3], 1):
        name = insight.name
        
        explanation = _generate_ingredient_explanation(name, full_context)
        
        confidence_text = _confidence_to_text(insight.confidence)
        line = f"{idx}. **{name}** - {explanation} ({confidence_text})"
        
        formatted_insights.append(line)
    
    return "\n".join(formatted_insights)


def _generate_ingredient_explanation(ingredient_name: str, context: str) -> str:
    """
    Generate friendly, context-aware explanation for specific ingredients.
    Returns human-friendly text that explains what users should know.
    """
    name_lower = ingredient_name.lower()
    
    # Context flags
    is_kids = any(word in context for word in ["kid", "child", "toddler", "baby"])
    is_diabetes = any(word in context for word in ["diabetes", "blood sugar", "glucose"])
    is_heart = any(word in context for word in ["heart", "cholesterol", "cardiovascular"])
    is_vegan = "vegan" in context
    is_vegetarian = "vegetarian" in context
    is_allergy = any(word in context for word in ["allergy", "allergic", "intolerance"])
    is_pregnant = any(word in context for word in ["pregnant", "pregnancy", "expecting"])
    
    # Sugar explanations
    # For vegan queries, focus on vegan status
    if is_vegan or is_vegetarian:
        if "natural flavor" in name_lower:
            return ("The source of natural flavors isn't always disclosed, making it difficult to verify if they're plant-based or animal-derived")
        elif "palm oil" in name_lower:
            return ("While technically vegan, palm oil production is linked to significant environmental damage and habitat loss for orangutans and other species")
        elif "sugar" in name_lower:
            return ("Some refined sugar is processed using bone char from animals, though this varies by brand and organic sugar typically avoids this")
        elif "gelatin" in name_lower:
            return ("Gelatin is made from animal bones and connective tissue, making it unsuitable for vegan and vegetarian diets")
        elif "whey" in name_lower or "casein" in name_lower or "milk" in name_lower:
            return ("This dairy ingredient is not suitable for vegan diets, though it is acceptable for lacto-vegetarians")
        elif "honey" in name_lower:
            return ("Honey involves the exploitation of bees and is avoided by most vegans")
        elif "lecithin" in name_lower and "soy" in name_lower:
            return ("Soy lecithin is plant-derived and fully vegan-friendly")
        else:
            return ("This ingredient appears to be plant-based, but verification from the manufacturer is recommended for strict vegan diets")
    
    # For non-vegan queries, focus on health implications
    if "sugar" in name_lower:
        if is_vegan:
            return ("Sugar is typically vegan, though some brands use bone char in processing. Look for organic or certified vegan sugar if this is a concern")
        elif is_kids:
            return ("This ingredient is commonly found in packaged foods, but items with added sugar "
                    "are generally better kept as occasional treats rather than everyday choices for children")
        elif is_diabetes:
            return ("Added sugars can cause rapid blood glucose spikes, making blood sugar management "
                    "more challenging throughout the day")
        else:
            return ("Foods with added sugar are best enjoyed in moderation, as regular consumption "
                    "can affect energy levels and overall health")
    
    # Palm oil explanations
    elif "palm oil" in name_lower:
        if is_vegan:
            return ("Palm oil itself is plant-based and vegan, though many vegans avoid it due to environmental concerns related to deforestation and habitat destruction")
        elif is_kids:
            return ("Palm oil contains more saturated fat than many other cooking oils, "
                    "so foods that include it are often better enjoyed occasionally rather than daily")
        elif is_heart:
            return ("This oil is high in saturated fat, which research suggests may affect cholesterol "
                    "levels when consumed frequently")
        else:
            return ("Palm oil contains more saturated fat than many other cooking oils, "
                    "so foods that include it are often better enjoyed occasionally rather than daily")
    
    # Sodium/Salt explanations
    elif "sodium" in name_lower or "salt" in name_lower:
        if is_heart:
            return ("High sodium intake can contribute to elevated blood pressure, which is worth "
                    "considering if heart health is a priority")
        elif is_kids:
            return ("Children's taste preferences can be shaped by early exposure, so choosing "
                    "lower-sodium options when possible may help establish healthier patterns")
        else:
            return ("Most people consume more sodium than recommended, so checking labels "
                    "can help with managing overall intake")
    
    # Trans fats / Hydrogenated oils
    elif "trans" in name_lower or "hydrogenated" in name_lower:
        return ("Trans fats have been linked to negative health effects, which is why many "
                "food manufacturers have moved away from using them")
    
    # Artificial colors
    elif "color" in name_lower or "dye" in name_lower:
        if is_kids:
            return ("Some children may be sensitive to artificial colors, though this varies "
                    "from child to child")
        else:
            return ("While approved for use, some people prefer to limit artificial additives "
                    "when choosing everyday foods")
    
    # High fructose corn syrup
    elif "high fructose corn syrup" in name_lower or "hfcs" in name_lower:
        return ("Like other added sugars, HFCS is best consumed in moderation as part "
                "of an overall balanced diet")
    
    # Artificial sweeteners
    elif any(word in name_lower for word in ["aspartame", "sucralose", "saccharin", "acesulfame"]):
        if is_vegan:
            return ("These artificial sweeteners are synthetically produced and considered vegan-friendly")
        elif is_diabetes:
            return ("Artificial sweeteners don't raise blood sugar, which can be helpful "
                    "for managing glucose levels")
        else:
            return ("These provide sweetness without calories, though some people prefer "
                    "to use them only occasionally")
    
    # Natural Flavors - VEGAN CONCERN
    elif "natural flavor" in name_lower or "natural flavour" in name_lower:
        if is_vegan:
            return ("Natural flavors can be derived from plant or animal sources. Without manufacturer confirmation, it's unclear if these are vegan")
        else:
            return ("Natural flavors can come from various plant or animal sources and are used to enhance taste")
    
    # Soy Lecithin
    elif "soy lecithin" in name_lower or "lecithin" in name_lower:
        if is_vegan:
            return ("Soy lecithin is plant-based and vegan. It's used as an emulsifier to help ingredients blend together")
        elif is_allergy:
            return ("Derived from soybeans, this may be a concern if you have soy allergies, though highly refined lecithin usually contains minimal soy protein")
        else:
            return ("An emulsifier derived from soybeans, commonly used to improve texture in processed foods")
    
    # Gelatin - NOT VEGAN
    elif "gelatin" in name_lower or "gelatine" in name_lower:
        if is_vegan or is_vegetarian:
            return ("Gelatin is derived from animal collagen (usually from pigs or cows) and is NOT vegan or vegetarian")
        else:
            return ("A protein derived from animal collagen, commonly used as a gelling agent")
    
    # Whey / Casein - NOT VEGAN
    elif "whey" in name_lower or "casein" in name_lower:
        if is_vegan or is_vegetarian:
            return ("This is a dairy-derived ingredient and is NOT vegan (though it is vegetarian)")
        else:
            return ("A milk protein commonly used in processed foods and protein supplements")
    
    # Honey - NOT VEGAN
    elif "honey" in name_lower:
        if is_vegan:
            return ("Honey is produced by bees and is not considered vegan by most vegans")
        else:
            return ("A natural sweetener produced by bees")
    
    # Carmine/Cochineal - NOT VEGAN
    elif "carmine" in name_lower or "cochineal" in name_lower:
        if is_vegan or is_vegetarian:
            return ("This red coloring is derived from crushed insects and is NOT vegan or vegetarian")
        else:
            return ("A natural red coloring derived from insects")
    
    # Preservatives
    elif any(word in name_lower for word in ["preservative", "benzoate", "sorbate", "bht", "bha"]):
        return ("Added to extend shelf life, these are generally recognized as safe in "
                "the amounts used in foods")
    
    # Generic fallback
    return f"This ingredient is commonly used in processed foods"


def _format_reasoning_from_insights(insights: List[IngredientInsight], user_intent: Dict) -> str:
    """
    Explain health implications in pleasant, informative language.
    Focus on WHY these ingredients matter for health.
    """
    concern = user_intent.get("primary_concern", "").lower()
    context = user_intent.get("context", "").lower()
    full_context = f"{concern} {context}"
    
    formatted_reasons = []
    
    for insight in insights[:3]:
        name = insight.name
        health_impact = _get_health_implication(name, full_context)
        
        if health_impact:
            formatted_reasons.append(f"• **{name}**: {health_impact}")
    
    return "\n".join(formatted_reasons) if formatted_reasons else "These ingredients may affect overall nutrition quality."


def _get_health_implication(ingredient_name: str, context: str) -> str:
    """
    Return pleasant but informative health implications.
    """
    name_lower = ingredient_name.lower()
    
    is_kids = any(word in context for word in ["kid", "child", "toddler", "baby"])
    is_diabetes = any(word in context for word in ["diabetes", "blood sugar", "glucose"])
    is_heart = any(word in context for word in ["heart", "cholesterol", "cardiovascular"])
    is_vegan = "vegan" in context or "vegetarian" in context
    is_allergy = any(word in context for word in ["allergy", "allergic", "intolerance"])
    
    # For vegan queries, focus on vegan status
    if is_vegan:
        if "sugar" in name_lower:
            return (
                "Some sugar is processed using animal-derived filters, which may matter for people following a strict vegan lifestyle"
            )
        elif "palm oil" in name_lower:
            return (
                "Palm oil is plant-based, but its environmental impact is often a consideration for ethically motivated vegans"
            )
        elif "natural flavor" in name_lower:
            return (
                "Natural flavors can come from plant or animal sources, and labels don’t always clarify which"
            )
        else:
            return (
                "This ingredient may require additional label verification for strict vegan preferences"
            )

    
    if "sugar" in name_lower:
        if is_kids:
            return ("Regular consumption of added sugars can affect children's energy patterns, "
                    "dental health, and may influence long-term eating habits")
        elif is_diabetes:
            return ("Added sugars directly impact blood glucose levels, requiring careful monitoring "
                    "and potentially affecting insulin management")
        else:
            return ("Excess sugar consumption has been linked to weight gain, energy fluctuations, "
                    "and increased risk of certain chronic conditions")
    
    elif "palm oil" in name_lower:
        if is_heart:
            return ("The saturated fat content may influence LDL cholesterol levels, which is "
                    "a consideration for cardiovascular health")
        else:
            return ("High in saturated fat, which health organizations recommend limiting for "
                    "overall heart health")
    
    elif "sodium" in name_lower or "salt" in name_lower:
        if is_heart:
            return ("Excess sodium intake is associated with elevated blood pressure, a key "
                    "factor in cardiovascular disease risk")
        else:
            return ("High sodium intake can affect fluid balance and blood pressure over time")
    
    elif "trans" in name_lower or "hydrogenated" in name_lower:
        return ("Trans fats raise LDL ('bad') cholesterol while lowering HDL ('good') cholesterol, "
                "which is why they're being phased out of foods")
    
    elif "color" in name_lower or "dye" in name_lower:
        if is_kids:
            return ("Some research has explored connections between artificial colors and behavior "
                    "in sensitive children, though results vary")
        else:
            return ("While generally recognized as safe, some people choose to minimize artificial "
                    "additives as a personal preference")
    
    return "Part of processed food formulation, best consumed in moderation"


def _format_uncertainty(uncertainty_note: str) -> str:
    """Format uncertainty in honest, transparent way"""
    
    honesty_phrases = [
        "I want to be upfront:",
        "Full transparency:",
        "Here's what's still being researched:"
    ]
    
    import random
    opening = random.choice(honesty_phrases)
    
    return f"{opening} {uncertainty_note}"


def _format_actionable_advice(advice_list: List[str]) -> str:
    """Format advice in actionable, friendly way"""
    
    formatted_advice = []
    action_emojis = ["✓", "→", "•"]
    
    for idx, advice in enumerate(advice_list):
        emoji = action_emojis[idx % len(action_emojis)]
        
        clean_advice = advice.strip().lstrip('*').strip()
        if clean_advice.startswith('**') and '**:' in clean_advice:
            clean_advice = clean_advice.split('**:', 1)[1].strip()
        
        if not clean_advice.endswith('.'):
            clean_advice += "."
        
        formatted_advice.append(f"{emoji} {clean_advice}")
    
    return "\n".join(formatted_advice)


def _confidence_to_text(confidence: ConfidenceLevel) -> str:
    """Convert confidence level to friendly text"""
    
    if confidence == ConfidenceLevel.HIGH:
        return "Well-established research"
    elif confidence == ConfidenceLevel.MEDIUM:
        return "Generally supported by research"
    else:
        return "Emerging research"


def _create_friendly_closing() -> str:
    """Create a helpful closing"""
    
    closings = [
        "Want to know more about any specific ingredient? Just ask!",
        "Have questions about anything? I'm here to help!",
        "Need more details on something? Let me know!",
        "Curious about alternatives? I can suggest some!"
    ]
    
    import random
    return random.choice(closings)


# Conversational style with personality
def format_conversational_output(
    ingredients: List[str],
    analysis: Dict,
    user_intent: Dict
) -> str:
    """
    Create super conversational output with personality
    More casual and engaging
    """
    
    concern = user_intent.get("primary_concern", "general health")
    
    output = f"Okay, so I looked at this product thinking about {concern}.\n\n"
    
    bottom_line = analysis.get("bottom_line", "")
    if "concern" in bottom_line.lower() or "avoid" in bottom_line.lower():
        output += "**Quick take:** 🚨 You might want to think twice about this one.\n\n"
    elif "good" in bottom_line.lower() or "okay" in bottom_line.lower():
        output += "**Quick take:** ✓ Not terrible, but could be better.\n\n"
    else:
        output += "**Quick take:** Here's what I found...\n\n"
    
    output += "**The important stuff:**\n"
    
    key_ingredients = analysis.get("key_ingredients", [])
    for ing in key_ingredients[:3]:
        name = ing.get("name", "")
        context = ing.get("context", "")
        
        if context:
            simple_context = context.split('.')[0]
            output += f"• **{name}** - {simple_context}\n"
    
    # Advice
    advice = analysis.get("actionable_advice", [])
    if advice:
        output += f"\n**My suggestion:**\n"
        for item in advice[:2]:
            output += f"→ {item}\n"
    
    output += "\n💬 Want me to explain anything in more detail?"
    
    return output


# Simplified output for mobile/small screens
def format_mobile_friendly_output(analysis: Dict) -> str:
    """
    Create ultra-concise output for mobile devices
    """
    
    output = []
    

    bottom_line = analysis.get("bottom_line", "Analysis complete.")
    output.append(f"**Verdict:** {bottom_line[:100]}...")
    

    output.append("\n**Watch out for:**")
    key_ingredients = analysis.get("key_ingredients", [])
    for ing in key_ingredients[:3]:
        name = ing.get("name", "")
        output.append(f"• {name}")
    

    advice = analysis.get("actionable_advice", [])
    if advice:
        output.append(f"\n**Action:** {advice[0]}")
    
    output.append("\n[Tap for full details]")
    
    return "\n".join(output)