from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field, field_validator
from typing import List, Literal, Optional

from app.core import rate_limit
from app.core.config import settings
from app.models.user import User
from app.core.security import get_current_user
from app.services.ollama_assistant import ollama_assistant

router = APIRouter(prefix="/assistant", tags=["Ollama AI Assistant"])

class ChatMessage(BaseModel):
    # Only these two: a client-supplied "system" message would override the assistant's instructions
    role: Literal["user", "assistant"]
    content: str

    @field_validator("content")
    @classmethod
    def _trim(cls, v: str) -> str:
        return v[:4000]

class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=4000)
    history: Optional[List[ChatMessage]] = Field(default_factory=list)

    @field_validator("history", mode="before")
    @classmethod
    def _recent(cls, v):
        # The web app sends the whole conversation; the model only uses the last few turns
        return v[-8:] if isinstance(v, list) else v

class ChatResponse(BaseModel):
    response: str
    source: str
    status: str

@router.post("/chat", response_model=ChatResponse)
async def chat_with_assistant(
    req: ChatRequest,
    current_user: User = Depends(get_current_user)
):
    """
    Endpoint to ask questions to local Ollama AI model (with smart fallback).
    """
    # Each call can keep the local model busy for up to 90 s
    await rate_limit.hit(f"assistant-user:{current_user.id}", settings.RATE_LIMIT_ASSISTANT_PER_USER,
                         "You're sending messages too quickly. Please wait a moment.")
    history_dicts = [{"role": h.role, "content": h.content} for h in req.history] if req.history else []
    result = await ollama_assistant.chat(user_message=req.message, history=history_dicts)
    return ChatResponse(
        response=result["response"],
        source=result["source"],
        status=result["status"]
    )
