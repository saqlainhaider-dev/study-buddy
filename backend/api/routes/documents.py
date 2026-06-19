import json
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from config import get_settings
from core.rag.ingestion import DocumentMetadata, ingest_document
from core.rag.vector_store import vector_store
from database import get_db
from models.db import Document
from models.schemas import (
    DocumentDeleteResponse,
    DocumentListResponse,
    DocumentResponse,
    DocumentUploadResponse,
)

router = APIRouter(prefix="/documents", tags=["documents"])

ALLOWED_EXTENSIONS = {".pdf", ".pptx"}


def _parse_topics(raw: str | None) -> list[str]:
    if not raw:
        return []
    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError:
        return []
    if not isinstance(parsed, list):
        return []
    return [str(topic) for topic in parsed]


def _to_response(document: Document) -> DocumentResponse:
    return DocumentResponse(
        doc_id=document.doc_id,
        filename=document.filename,
        course_name=document.course_name,
        chapter=document.chapter,
        topics=_parse_topics(document.topics),
        chunk_count=document.chunk_count,
        status=document.status,
        created_at=document.created_at,
    )


@router.post("/upload", response_model=DocumentUploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    course_name: str = Form(...),
    chapter: str = Form(...),
    db: AsyncSession = Depends(get_db),
):
    settings = get_settings()
    user_id = settings.default_user_id

    if not file.filename:
        raise HTTPException(status_code=400, detail="Filename is required")

    suffix = Path(file.filename).suffix.lower()
    if suffix not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type. Allowed: {', '.join(sorted(ALLOWED_EXTENSIONS))}",
        )

    content = await file.read()
    max_bytes = settings.max_upload_size_mb * 1024 * 1024
    if len(content) > max_bytes:
        raise HTTPException(
            status_code=400,
            detail=f"File exceeds {settings.max_upload_size_mb}MB limit",
        )

    doc_id = str(uuid.uuid4())
    upload_dir = Path(settings.uploads_dir) / user_id
    upload_dir.mkdir(parents=True, exist_ok=True)
    stored_name = f"{doc_id}_{Path(file.filename).name}"
    file_path = upload_dir / stored_name
    file_path.write_bytes(content)

    document = Document(
        doc_id=doc_id,
        user_id=user_id,
        filename=file.filename,
        course_name=course_name.strip(),
        chapter=chapter.strip(),
        status="processing",
        file_path=str(file_path),
    )
    db.add(document)

    metadata = DocumentMetadata(
        doc_id=doc_id,
        course_name=course_name.strip(),
        chapter=chapter.strip(),
        user_id=user_id,
    )

    try:
        result = await ingest_document(
            str(file_path),
            metadata,
            vector_store.client,
        )
        document.chunk_count = result.total_chunks
        document.topics = json.dumps(result.topics)
        document.status = "processed" if result.total_chunks > 0 else "empty"
    except Exception as exc:
        file_path.unlink(missing_ok=True)
        await vector_store.delete_by_doc_id(doc_id)
        raise HTTPException(status_code=500, detail=f"Ingestion failed: {exc}") from exc

    return DocumentUploadResponse(
        doc_id=doc_id,
        filename=file.filename,
        topics=result.topics,
        chunk_count=result.total_chunks,
        status=document.status,
    )


@router.get("/", response_model=DocumentListResponse)
async def list_documents(db: AsyncSession = Depends(get_db)):
    user_id = get_settings().default_user_id
    result = await db.execute(
        select(Document)
        .where(Document.user_id == user_id)
        .order_by(Document.created_at.desc())
    )
    documents = result.scalars().all()
    return DocumentListResponse(documents=[_to_response(doc) for doc in documents])


@router.delete("/{doc_id}", response_model=DocumentDeleteResponse)
async def delete_document(doc_id: str, db: AsyncSession = Depends(get_db)):
    user_id = get_settings().default_user_id
    result = await db.execute(
        select(Document).where(
            Document.doc_id == doc_id,
            Document.user_id == user_id,
        )
    )
    document = result.scalar_one_or_none()
    if document is None:
        raise HTTPException(status_code=404, detail="Document not found")

    await vector_store.delete_by_doc_id(doc_id)
    if document.file_path:
        Path(document.file_path).unlink(missing_ok=True)

    await db.delete(document)
    return DocumentDeleteResponse(message="Document deleted", doc_id=doc_id)
