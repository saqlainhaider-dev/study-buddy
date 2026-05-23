from fastapi import APIRouter

from models.schemas import LearningSessionRequest

router = APIRouter(prefix="/learning", tags=["learning"])


@router.post("/session")
async def start_or_continue_session(body: LearningSessionRequest):
  return {
    "session_id": body.session_id or 0,
    "reply": "Adaptive learning session — coming soon",
    "state": {},
  }


@router.get("/session/{session_id}")
async def get_learning_session(session_id: int):
  return {"session_id": session_id, "state": {}, "status": "placeholder"}
