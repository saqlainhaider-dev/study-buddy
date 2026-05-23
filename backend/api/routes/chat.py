from fastapi import APIRouter

from models.schemas import ChatRequest

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("/")
async def send_message(body: ChatRequest):
  return {"session_id": body.session_id or 0, "reply": "Chat endpoint — coming soon"}


@router.get("/sessions/{session_id}")
async def get_session(session_id: int):
  return {"session_id": session_id, "messages": [], "status": "placeholder"}
