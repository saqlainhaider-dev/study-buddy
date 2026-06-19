"""PDF/PPTX parse → chunk → embed → store pipeline."""

from __future__ import annotations

import asyncio
import json
import uuid
from dataclasses import dataclass
from pathlib import Path

import fitz
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langsmith import traceable
from openai import AsyncOpenAI
from pptx import Presentation
from pydantic import BaseModel, Field
from qdrant_client import AsyncQdrantClient
from qdrant_client.http import models as qmodels

from config import get_settings

EMBEDDING_MODEL = "text-embedding-3-small"
EMBEDDING_DIMENSION = 1536
CHUNK_SIZE = 800
CHUNK_OVERLAP = 100
TOPIC_MODEL = "gpt-4o-mini"
TOPIC_SAMPLE_CHARS = 12_000


class DocumentMetadata(BaseModel):
    doc_id: str
    course_name: str
    chapter: str
    user_id: str


class IngestionResult(BaseModel):
    total_chunks: int
    topics: list[str] = Field(default_factory=list)


@dataclass(frozen=True)
class PageContent:
    text: str
    page_num: int


@dataclass(frozen=True)
class TextChunk:
    text: str
    page_num: int
    chunk_index: int


def _parse_pdf(file_path: str) -> list[PageContent]:
    doc = fitz.open(file_path)
    pages: list[PageContent] = []
    try:
        for page_index in range(len(doc)):
            page = doc[page_index]
            text = page.get_text().strip()
            if text:
                pages.append(PageContent(text=text, page_num=page_index + 1))
    finally:
        doc.close()
    return pages


def _parse_pptx(file_path: str) -> list[PageContent]:
    presentation = Presentation(file_path)
    slides: list[PageContent] = []
    for slide_index, slide in enumerate(presentation.slides, start=1):
        parts: list[str] = []
        for shape in slide.shapes:
            if not hasattr(shape, "text"):
                continue
            text = shape.text.strip()
            if text:
                parts.append(text)
        slide_text = "\n".join(parts).strip()
        if slide_text:
            slides.append(PageContent(text=slide_text, page_num=slide_index))
    return slides


def _parse_document(file_path: str) -> list[PageContent]:
    suffix = Path(file_path).suffix.lower()
    if suffix == ".pdf":
        return _parse_pdf(file_path)
    if suffix in {".pptx", ".ppt"}:
        if suffix == ".ppt":
            raise ValueError("Legacy .ppt files are not supported; use .pptx")
        return _parse_pptx(file_path)
    raise ValueError(f"Unsupported file type: {suffix}")


def _chunk_pages(pages: list[PageContent]) -> list[TextChunk]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
    )
    chunks: list[TextChunk] = []
    chunk_index = 0
    for page in pages:
        for piece in splitter.split_text(page.text):
            chunks.append(
                TextChunk(
                    text=piece,
                    page_num=page.page_num,
                    chunk_index=chunk_index,
                )
            )
            chunk_index += 1
    return chunks


async def _parse_document_async(file_path: str) -> list[PageContent]:
    return await asyncio.to_thread(_parse_document, file_path)


async def _ensure_collection(qdrant_client: AsyncQdrantClient) -> None:
    settings = get_settings()
    collections = await qdrant_client.get_collections()
    names = {collection.name for collection in collections.collections}
    if settings.qdrant_collection not in names:
        await qdrant_client.create_collection(
            collection_name=settings.qdrant_collection,
            vectors_config=qmodels.VectorParams(
                size=EMBEDDING_DIMENSION,
                distance=qmodels.Distance.COSINE,
            ),
        )


async def _embed_chunks(chunks: list[TextChunk]) -> list[list[float]]:
    settings = get_settings()
    client = AsyncOpenAI(api_key=settings.openai_api_key)
    response = await client.embeddings.create(
        model=EMBEDDING_MODEL,
        input=[chunk.text for chunk in chunks],
    )
    return [item.embedding for item in response.data]


async def _store_chunks(
    qdrant_client: AsyncQdrantClient,
    chunks: list[TextChunk],
    vectors: list[list[float]],
    metadata: DocumentMetadata,
) -> int:
    points = [
        qmodels.PointStruct(
            id=str(uuid.uuid4()),
            vector=vector,
            payload={
                "doc_id": metadata.doc_id,
                "user_id": metadata.user_id,
                "course": metadata.course_name,
                "chapter": metadata.chapter,
                "page_num": chunk.page_num,
                "chunk_index": chunk.chunk_index,
                "text": chunk.text,
            },
        )
        for chunk, vector in zip(chunks, vectors, strict=True)
    ]
    if not points:
        return 0

    settings = get_settings()
    await qdrant_client.upsert(collection_name=settings.qdrant_collection, points=points)
    return len(points)


@traceable(name="extract_topics")
async def extract_topics(content: str) -> list[str]:
    settings = get_settings()
    client = AsyncOpenAI(api_key=settings.openai_api_key)
    sample = content[:TOPIC_SAMPLE_CHARS]

    response = await client.chat.completions.create(
        model=TOPIC_MODEL,
        response_format={"type": "json_object"},
        messages=[
            {
                "role": "system",
                "content": (
                    "Extract 5-10 concise topic names from the study material. "
                    "Return JSON: {\"topics\": [\"topic1\", \"topic2\", ...]}"
                ),
            },
            {"role": "user", "content": sample},
        ],
        temperature=0.2,
    )

    raw = response.choices[0].message.content or "{}"
    parsed = json.loads(raw)
    topics = parsed.get("topics", [])
    if not isinstance(topics, list):
        return []
    return [str(topic).strip() for topic in topics if str(topic).strip()][:10]


@traceable(name="ingest_document")
async def ingest_document(
    file_path: str,
    metadata: DocumentMetadata,
    qdrant_client: AsyncQdrantClient,
) -> IngestionResult:
    """Parse, chunk, embed, and store a document in Qdrant."""
    pages = await _parse_document_async(file_path)
    if not pages:
        return IngestionResult(total_chunks=0, topics=[])

    chunks = _chunk_pages(pages)
    full_text = "\n\n".join(page.text for page in pages)

    await _ensure_collection(qdrant_client)
    vectors = await _embed_chunks(chunks)
    total_chunks = await _store_chunks(qdrant_client, chunks, vectors, metadata)
    topics = await extract_topics(full_text)

    return IngestionResult(total_chunks=total_chunks, topics=topics)
