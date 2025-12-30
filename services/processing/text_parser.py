"""
Text Parser Service
Extract and clean ingredient lists from raw text input
"""

import re
from typing import List

def parse_ingredient_text(text: str) -> List[str]:
    """
    Parse ingredient text and extract individual ingredients
    
    Handles various formats:
    - "Ingredients: wheat flour, sugar, palm oil..."
    - "wheat flour, sugar, palm oil"
    - Multiline ingredient lists
    - Lists with parentheses (sub-ingredients)
    - Complex nested ingredients like "DARK CHOCOLATE CHUNK (CHOCOLATE LIQUOR, SUGAR, DEXTROSE)"
    
    Args:
        text: Raw text containing ingredients
    
    Returns:
        List of cleaned ingredient names
    """
    
    if not text or not text.strip():
        return []
    
    # Clean the text
    text = text.strip()
    
    # Remove common prefixes
    text = re.sub(r'^(ingredients?:?\s*)', '', text, flags=re.IGNORECASE)
    text = re.sub(r'^(contains?:?\s*)', '', text, flags=re.IGNORECASE)
    
    # Replace newlines with spaces for better processing
    text = text.replace('\n', ' ').replace('\r', ' ')
    
    # Split by commas (main ingredient separator)
    if ',' in text:
        raw_ingredients = text.split(',')
    # Try semicolon
    elif ';' in text:
        raw_ingredients = text.split(';')
    # Single ingredient or space-separated
    else:
        raw_ingredients = [text]
    
    # Clean each ingredient
    cleaned_ingredients = []
    
    for ing in raw_ingredients:
        cleaned = _clean_ingredient(ing)
        if cleaned and len(cleaned) > 2:
            cleaned_ingredients.append(cleaned)
    
    # extract main ingredients from complex entries
    final_ingredients = []
    
    for ing in cleaned_ingredients:
        # If ingredient has parentheses, extract the main part
        if '(' in ing:
            main_part = ing.split('(')[0].strip()
            if main_part:
                final_ingredients.append(main_part)
            # Also extract sub-ingredients if they exist
            sub_parts = _extract_sub_ingredients(ing)
            final_ingredients.extend(sub_parts)
        else:
            final_ingredients.append(ing)
    
    # Remove duplicates while preserving order
    seen = set()
    unique_ingredients = []
    for ing in final_ingredients:
        ing_lower = ing.lower()
        if ing_lower not in seen:
            seen.add(ing_lower)
            unique_ingredients.append(ing)
    
    return unique_ingredients


def _extract_sub_ingredients(ingredient: str) -> List[str]:
    """
    Extract sub-ingredients from parentheses
    e.g., "CHOCOLATE CHUNK (SUGAR, COCOA)" -> ["Sugar", "Cocoa"]
    """
    
    sub_ingredients = []
    
    # Find content in parentheses
    matches = re.findall(r'\((.*?)\)', ingredient)
    
    for match in matches:
        # Split by comma
        parts = match.split(',')
        for part in parts:
            cleaned = _clean_ingredient(part)
            if cleaned and len(cleaned) > 2:
                sub_ingredients.append(cleaned)
    
    return sub_ingredients


def _clean_ingredient(ingredient: str) -> str:
    """
    Clean individual ingredient string
    
    Removes:
    - Extra whitespace
    - Bullet points, numbers
    - Special characters (except &, -, /)
    """
    
    # Remove leading numbers and bullets
    ingredient = re.sub(r'^\s*[\d•\-*]+[\.\)]\s*', '', ingredient)
    
    # Remove brackets
    ingredient = re.sub(r'\[[^\]]*\]', '', ingredient)
    
    # Remove extra whitespace
    ingredient = ' '.join(ingredient.split())
    
    # Remove "and" at the end
    ingredient = re.sub(r'\s+and\s*$', '', ingredient, flags=re.IGNORECASE)
    
    # Convert to title case if all caps (looks better in UI)
    if ingredient.isupper() and len(ingredient) > 3:
        ingredient = ingredient.title()
    
    return ingredient.strip()


def extract_allergens(text: str) -> List[str]:
    """
    Extract allergen information from text
    
    Looks for "Contains:" sections or parenthetical allergen info
    """
    
    allergens = []
    
    # Look for "Contains:" section
    contains_match = re.search(r'contains?:?\s*([^.]+)', text, re.IGNORECASE)
    if contains_match:
        allergen_text = contains_match.group(1)
        allergens = [a.strip() for a in re.split(r'[,;]', allergen_text)]
    
    # Also check for common allergen keywords in parentheses
    common_allergens = ['milk', 'egg', 'fish', 'shellfish', 'tree nuts', 'peanuts', 
                       'wheat', 'soy', 'gluten']
    
    text_lower = text.lower()
    for allergen in common_allergens:
        if allergen in text_lower and allergen not in [a.lower() for a in allergens]:
            allergens.append(allergen.title())
    
    return allergens


def is_ingredient_list(text: str) -> bool:
    """
    Determine if text looks like an ingredient list
    
    Returns True if text contains:
    - "Ingredients:" keyword
    - Multiple comma-separated items
    - Common ingredient names
    """
    
    text_lower = text.lower()
    
    # Check for keyword
    if 'ingredient' in text_lower:
        return True
    
    # Check for comma-separated format
    if text.count(',') >= 2:
        return True
    
    # Check for common ingredient words
    common_words = ['flour', 'sugar', 'salt', 'oil', 'water', 'milk', 
                   'extract', 'acid', 'color', 'flavor']
    
    word_count = sum(1 for word in common_words if word in text_lower)
    
    return word_count >= 2


# Example usage patterns
def get_example_formats() -> List[str]:
    """
    Return example ingredient list formats for user guidance
    """
    return [
        "Ingredients: Wheat flour, Sugar, Palm oil, Salt",
        "Wheat flour, Sugar, Palm oil, Salt",
        "Ingredients:\n1. Wheat flour\n2. Sugar\n3. Palm oil",
        "Contains: Wheat, Milk, Soy"
    ]