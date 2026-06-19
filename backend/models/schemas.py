from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


# ── Documents ──────────────────────────────────────────────────────────────

class DocumentUploadResponse(BaseModel):
    doc_id: str
    filename: str
    topics: list[str]
    chunk_count: int
    status: str


class DocumentResponse(BaseModel):
    doc_id: str
    filename: str
    course_name: str
    chapter: str
    topics: list[str]
    chunk_count: int
    status: str
    created_at: datetime


class DocumentListResponse(BaseModel):
    documents: list[DocumentResponse]


class DocumentDeleteResponse(BaseModel):
    message: str
    doc_id: str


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
