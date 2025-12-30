"""
Uncertainty Calculator
This functionality is already integrated into health_analyzer.py
This file is optional - included for completeness
"""

from typing import Dict

def calculate_uncertainty_score(analysis_text: str) -> Dict:
    """
    Calculate uncertainty score based on language used in analysis
    
    Args:
        analysis_text: The analysis response text
    
    Returns:
        Dict with uncertainty metrics
    """
    
    text_lower = analysis_text.lower()
    
    # Uncertainty indicators
    uncertain_words = [
        "might", "may", "could", "possibly", "perhaps",
        "uncertain", "unclear", "limited research", "conflicting studies",
        "not enough data", "more research needed"
    ]
    
    certain_words = [
        "proven", "established", "clearly", "definitively",
        "research shows", "studies confirm", "well-documented"
    ]
    
    # Count occurrences
    uncertain_count = sum(1 for word in uncertain_words if word in text_lower)
    certain_count = sum(1 for word in certain_words if word in text_lower)
    
    # Calculate score
    total_indicators = uncertain_count + certain_count
    if total_indicators == 0:
        uncertainty_score = 0.5
    else:
        uncertainty_score = uncertain_count / total_indicators
    
    return {
        "score": round(uncertainty_score, 2),
        "level": "high" if uncertainty_score > 0.6 else "medium" if uncertainty_score > 0.3 else "low",
        "uncertain_indicators": uncertain_count,
        "certain_indicators": certain_count
    }