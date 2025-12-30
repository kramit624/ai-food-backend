"""
LLM Integration Package
Handles all LLM API interactions
"""

from .groq_client import GroqClient, groq_client
from .prompt_templates import (
    INTENT_DETECTION_PROMPT,
    HEALTH_ANALYSIS_PROMPT,
    create_analysis_prompt
)

__all__ = [
    'GroqClient',
    'groq_client',
    'INTENT_DETECTION_PROMPT',
    'HEALTH_ANALYSIS_PROMPT',
    'create_analysis_prompt'
]
