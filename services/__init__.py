"""
AI Services Package
Core business logic for ingredient analysis
"""

from .llm.groq_client import groq_client

__all__ = ['groq_client']