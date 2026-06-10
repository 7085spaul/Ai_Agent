from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
import uuid


class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None


class EvalScores(BaseModel):
    groundedness: float = Field(ge=0.0, le=1.0)
    relevance: float = Field(ge=0.0, le=1.0)
    confidence: float = Field(ge=0.0, le=1.0)
    flagged: bool
    reasoning: str


class ChatResponse(BaseModel):
    response: str
    eval: EvalScores
    tools_called: List[str]
    session_id: str


class Message(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    session_id: str
    role: str  # "user" or "assistant"
    content: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    tools_called: List[str] = []
    eval_scores: Optional[Dict[str, Any]] = None


class MemoryEntry(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    key: str
    value: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class ConversationHistory(BaseModel):
    user_id: str
    messages: List[Message]
