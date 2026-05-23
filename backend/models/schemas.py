from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


# ── Documents ──────────────────────────────────────────────────────────────

class DocumentUploadResponse(BaseModel):
    id: int
    filename: str
    topic: str | None = None
    status: str
    message: str = "Document uploaded successfully"


class DocumentResponse(BaseModel):
    id: int
    filename: str
    topic: str | None
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}


# ── Assessments ────────────────────────────────────────────────────────────

class GenerateAssessmentRequest(BaseModel):
    document_id: int
    num_questions: int = Field(default=5, ge=1, le=20)
    question_types: list[str] = Field(default=["mcq", "short", "long"])


class QuestionSchema(BaseModel):
    id: int | None = None
    question_type: str
    content: str
    options: list[str] | None = None


class AssessmentResponse(BaseModel):
    id: int
    document_id: int
    title: str
    questions: list[QuestionSchema] = []


class SubmitAttemptRequest(BaseModel):
    answers: dict[str, str]  # question_id -> answer


class AttemptResponse(BaseModel):
    id: int
    assessment_id: int
    score: float | None
    feedback: str | None


# ── Chat ─────────────────────────────────────────────────────────────────────

class ChatRequest(BaseModel):
    topic: str
    message: str
    session_id: int | None = None


class ChatResponse(BaseModel):
    session_id: int
    reply: str


# ── Learning ─────────────────────────────────────────────────────────────────

class LearningSessionRequest(BaseModel):
    topic: str
    message: str | None = None
    session_id: int | None = None


class LearningSessionResponse(BaseModel):
    session_id: int
    reply: str
    state: dict[str, Any] | None = None


# ── Health ───────────────────────────────────────────────────────────────────

class HealthResponse(BaseModel):
    status: str
    qdrant: str
