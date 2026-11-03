from fastapi import APIRouter, Depends
from pydantic import BaseModel
from typing import List, Optional

from app.models.user import User
from app.core.security import get_current_user
from app.services.ollama_assistant import ollama_assistant

router = APIRouter(prefix="/assistant", tags=["Ollama AI Assistant"])

class ChatMessage(BaseModel):
    role: str  # 'user' | 'assistant'
    content: str

class ChatRequest(BaseModel):
    message: str
    history: Optional[List[ChatMessage]] = []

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
    history_dicts = [{"role": h.role, "content": h.content} for h in req.history] if req.history else []
    result = await ollama_assistant.chat(user_message=req.message, history=history_dicts)
    return ChatResponse(
        response=result["response"],
        source=result["source"],
        status=result["status"]
    )
