"""RAG-powered conversational chain (placeholder)."""


async def chat(topic: str, message: str, session_id: int | None = None) -> dict:
    """Send a message to the topic chatbot."""
    return {
        "session_id": session_id or 0,
        "reply": f"Chatbot for '{topic}' is not yet implemented.",
    }
