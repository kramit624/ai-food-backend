from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from enum import Enum


# ENUMS


class InputType(str, Enum):
    TEXT = "text"
    IMAGE = "image"
    VOICE = "voice"

class ConfidenceLevel(str, Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"

class MessageRole(str, Enum):
    USER = "user"
    ASSISTANT = "assistant"


# REQUEST MODELS


class AnalysisRequest(BaseModel):
    input_type: InputType
    content: str
    user_context: Optional[str] = None
    user_id: Optional[str] = None
    conversation_id: Optional[str] = None

class ConversationRequest(BaseModel):
    conversation_id: Optional[str] = None
    user_message: Optional[str]
    ingredients: Optional[List[str]] = None
    user_id: Optional[str] = None


# RESPONSE MODELS


class IngredientInsight(BaseModel):
    name: str
    category: Optional[str] = None
    health_impact: str
    why_it_matters: str
    confidence: ConfidenceLevel
    concerns: List[str] = []

class AnalysisResponse(BaseModel):
    analysis_id: str
    detected_intent: str
    ingredients: List[str]
    insights: List[IngredientInsight]
    summary: str
    actionable_advice: List[str]
    plain_language_output: str
    uncertainty_note: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class ConversationResponse(BaseModel):
    conversation_id: str
    response: str
    follow_up_suggestions: List[str] = []
    confidence: ConfidenceLevel


# CHAT MODELS (MongoDB)


class Conversation(BaseModel):
    conversation_id: str
    user_id: Optional[str] = None
    title: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class Message(BaseModel):
    conversation_id: str
    user_id: Optional[str] = None
    role: MessageRole
    content: str
    ingredients: Optional[List[str]] = None
    confidence: Optional[ConfidenceLevel] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)


# HISTORY


class AnalysisHistory(BaseModel):
    user_id: Optional[str] = None
    analysis_id: str
    input_type: InputType
    ingredients: List[str]
    summary: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
