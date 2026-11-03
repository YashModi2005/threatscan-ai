import httpx
import asyncio
from typing import Dict, Any, List, Optional

OLLAMA_TAGS_URL = "http://localhost:11434/api/tags"
OLLAMA_CHAT_URL = "http://localhost:11434/api/chat"

SYSTEM_PROMPT = """You are ThreatScan AI Assistant, a friendly and expert cybersecurity AI chatbot powered by local LLM.
Answer user questions directly, conversationally, and accurately.
Be concise and clear."""

class OllamaAssistantService:
    _cached_model: str = "llama3.1:latest"

    @classmethod
    async def get_active_ollama_model(cls) -> str:
        """Auto-detects installed models from local Ollama instance with cached fallback."""
        try:
            async with httpx.AsyncClient(timeout=3.0) as client:
                res = await client.get(OLLAMA_TAGS_URL)
                if res.status_code == 200:
                    models = res.json().get("models", [])
                    if models:
                        detected = models[0].get("name", "llama3.1:latest")
                        cls._cached_model = detected
                        return detected
        except Exception:
            pass
        return cls._cached_model

    @classmethod
    async def chat(cls, user_message: str, history: List[Dict[str, str]] = None) -> Dict[str, Any]:
        """
        Sends user message directly to local Ollama LLM (llama3.1:latest) with keep_alive memory persistence.
        """
        active_model = await cls.get_active_ollama_model()

        messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        if history:
            for h in history[-4:]:
                messages.append({"role": h.get("role", "user"), "content": h.get("content", "")})
        messages.append({"role": "user", "content": user_message})

        for attempt in range(2):
            try:
                async with httpx.AsyncClient(timeout=90.0) as client:
                    res = await client.post(
                        OLLAMA_CHAT_URL,
                        json={
                            "model": active_model,
                            "messages": messages,
                            "keep_alive": "10m",
                            "options": {
                                "num_predict": 120,
                                "temperature": 0.6
                            },
                            "stream": False
                        }
                    )
                    if res.status_code == 200:
                        data = res.json()
                        response_text = data.get("message", {}).get("content", "")
                        if response_text and response_text.strip():
                            return {
                                "response": response_text.strip(),
                                "source": f"Ollama Local LLM ({active_model})",
                                "status": "online"
                            }
            except Exception as e:
                print(f"Ollama query attempt {attempt+1} error: {e}")
                if attempt == 0:
                    await asyncio.sleep(0.5)

        return {
            "response": f"⚠️ **Ollama AI Disconnected:** Could not connect to local Ollama model (`{active_model}`). Please ensure Ollama application is running on `http://localhost:11434`.",
            "source": "ThreatScan AI System",
            "status": "offline"
        }

ollama_assistant = OllamaAssistantService()
