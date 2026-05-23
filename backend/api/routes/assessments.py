from fastapi import APIRouter

from models.schemas import GenerateAssessmentRequest, SubmitAttemptRequest

router = APIRouter(prefix="/assessments", tags=["assessments"])


@router.post("/generate")
async def generate_assessment(body: GenerateAssessmentRequest):
  return {"message": "Assessment generation — coming soon", "document_id": body.document_id}


@router.get("/{assessment_id}")
async def get_assessment(assessment_id: int):
  return {"id": assessment_id, "questions": [], "status": "placeholder"}


@router.post("/{assessment_id}/attempt")
async def submit_attempt(assessment_id: int, body: SubmitAttemptRequest):
  return {"message": "Attempt submitted — coming soon", "assessment_id": assessment_id}


@router.get("/{assessment_id}/attempts/{attempt_id}")
async def get_attempt(assessment_id: int, attempt_id: int):
  return {"assessment_id": assessment_id, "attempt_id": attempt_id, "score": None, "feedback": None}
