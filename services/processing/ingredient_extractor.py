"""
Ingredient Extractor
Advanced extraction logic (optional enhancement)
Basic extraction is already in text_parser.py
"""

import re
from typing import List, Dict

def extract_ingredients_advanced(text: str) -> Dict:
    """
    Advanced ingredient extraction with categorization
    
    Args:
        text: Raw text containing ingredients
    
    Returns:
        Dict with categorized ingredients
    """
    
    from services.processing.text_parser import parse_ingredient_text
    
    # Get basic ingredient list
    ingredients = parse_ingredient_text(text)
    
    # Categorize ingredients
    categorized = {
        "preservatives": [],
        "sweeteners": [],
        "colors": [],
        "fats": [],
        "grains": [],
        "other": []
    }
    
    for ingredient in ingredients:
        ing_lower = ingredient.lower()
        
        if any(word in ing_lower for word in ["benzoate", "sorbate", "preservative", "sulfite"]):
            categorized["preservatives"].append(ingredient)
        elif any(word in ing_lower for word in ["sugar", "syrup", "sweetener", "fructose", "glucose"]):
            categorized["sweeteners"].append(ingredient)
        elif any(word in ing_lower for word in ["color", "dye", "yellow", "red", "blue", "fd&c"]):
            categorized["colors"].append(ingredient)
        elif any(word in ing_lower for word in ["oil", "fat", "palm", "hydrogenated"]):
            categorized["fats"].append(ingredient)
        elif any(word in ing_lower for word in ["flour", "wheat", "grain", "starch"]):
            categorized["grains"].append(ingredient)
        else:
            categorized["other"].append(ingredient)
    
    return {
        "all_ingredients": ingredients,
        "categorized": categorized,
        "total_count": len(ingredients)
    }


def extract_allergens_from_ingredients(ingredients: List[str]) -> List[str]:
    """
    Identify potential allergens from ingredient list
    """
    
    allergens = []
    common_allergens = {
        "milk": ["milk", "dairy", "whey", "casein", "lactose"],
        "eggs": ["egg", "albumin"],
        "fish": ["fish"],
        "shellfish": ["shellfish", "shrimp", "crab", "lobster"],
        "tree nuts": ["almond", "cashew", "walnut", "pecan", "hazelnut"],
        "peanuts": ["peanut"],
        "wheat": ["wheat", "gluten"],
        "soy": ["soy", "soybean"]
    }
    
    for allergen_name, keywords in common_allergens.items():
        for ingredient in ingredients:
            ing_lower = ingredient.lower()
            if any(keyword in ing_lower for keyword in keywords):
                if allergen_name not in allergens:
                    allergens.append(allergen_name)
    
    return allergens


# services/data/__init__.py

"""
Data Package
Contains reference data and mock databases
"""

pass


# services/data/ingredient_database.py

"""
Ingredient Database
Simulated/mock ingredient data for offline fallback
"""

MOCK_INGREDIENT_DATA = {
    "sugar": {
        "category": "sweetener",
        "health_impact": "high glycemic index, linked to weight gain and diabetes",
        "concerns": ["blood sugar spikes", "weight gain", "dental health"],
        "alternatives": ["stevia", "monk fruit", "erythritol"]
    },
    "wheat flour": {
        "category": "grain",
        "health_impact": "refined carbohydrate, low fiber",
        "concerns": ["blood sugar", "gluten sensitivity"],
        "alternatives": ["whole wheat flour", "almond flour", "coconut flour"]
    },
    "palm oil": {
        "category": "fat",
        "health_impact": "high in saturated fat",
        "concerns": ["heart health", "cholesterol", "environmental impact"],
        "alternatives": ["olive oil", "coconut oil", "avocado oil"]
    },
    "high fructose corn syrup": {
        "category": "sweetener",
        "health_impact": "highly processed sweetener, linked to metabolic issues",
        "concerns": ["obesity", "diabetes", "fatty liver disease"],
        "alternatives": ["honey", "maple syrup", "dates"]
    },
    "sodium benzoate": {
        "category": "preservative",
        "health_impact": "generally recognized as safe in small amounts",
        "concerns": ["potential hyperactivity in children", "allergic reactions"],
        "alternatives": ["natural preservation methods", "vitamin E"]
    },
    "yellow 5": {
        "category": "artificial color",
        "health_impact": "synthetic food dye",
        "concerns": ["hyperactivity in children", "allergic reactions"],
        "alternatives": ["turmeric", "beta-carotene", "annatto"]
    },
    "red 40": {
        "category": "artificial color",
        "health_impact": "synthetic food dye",
        "concerns": ["hyperactivity", "potential carcinogen (debated)"],
        "alternatives": ["beet juice", "paprika", "lycopene"]
    }
}

def get_ingredient_info(ingredient_name: str) -> dict:
    """
    Get mock ingredient information
    
    Args:
        ingredient_name: Name of ingredient to lookup
    
    Returns:
        Dict with ingredient information or None
    """
    
    ingredient_lower = ingredient_name.lower()
    
    # Direct match
    if ingredient_lower in MOCK_INGREDIENT_DATA:
        return MOCK_INGREDIENT_DATA[ingredient_lower]
    
    # Partial match
    for key, data in MOCK_INGREDIENT_DATA.items():
        if key in ingredient_lower or ingredient_lower in key:
            return data
    
    return None
