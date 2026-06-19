import json
from pathlib import Path
from unittest.mock import AsyncMock, patch

import fitz
import pytest
from httpx import ASGITransport, AsyncClient

from core.rag.ingestion import IngestionResult
from main import app


@pytest.fixture
def sample_pdf(tmp_path: Path) -> Path:
    path = tmp_path / "sample.pdf"
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((72, 72), "Photosynthesis converts light energy into chemical energy.")
    doc.save(path)
    doc.close()
    return path


@pytest.mark.asyncio
async def test_upload_rejects_unsupported_file_type():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post(
            "/api/documents/upload",
            data={"course_name": "Biology", "chapter": "Energy"},
            files={"file": ("notes.txt", b"hello", "text/plain")},
        )

    assert response.status_code == 400
    assert "Unsupported file type" in response.json()["detail"]


@pytest.mark.asyncio
async def test_upload_processes_document(sample_pdf: Path):
    mocked_result = IngestionResult(
        total_chunks=3,
        topics=["Photosynthesis", "Chlorophyll"],
    )

    with patch(
        "api.routes.documents.ingest_document",
        new=AsyncMock(return_value=mocked_result),
    ):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            upload = await client.post(
                "/api/documents/upload",
                data={"course_name": "Biology 101", "chapter": "Cell Energy"},
                files={
                    "file": (
                        "sample.pdf",
                        sample_pdf.read_bytes(),
                        "application/pdf",
                    )
                },
            )
            assert upload.status_code == 200
            body = upload.json()
            assert body["status"] == "processed"
            assert body["chunk_count"] == 3
            assert "Photosynthesis" in body["topics"]
            doc_id = body["doc_id"]

            listing = await client.get("/api/documents/")
            assert listing.status_code == 200
            documents = listing.json()["documents"]
            assert len(documents) == 1
            assert documents[0]["doc_id"] == doc_id
            assert documents[0]["course_name"] == "Biology 101"

            deleted = await client.delete(f"/api/documents/{doc_id}")
            assert deleted.status_code == 200
            assert deleted.json()["doc_id"] == doc_id

            listing_after = await client.get("/api/documents/")
            assert listing_after.json()["documents"] == []


@pytest.mark.asyncio
async def test_ingestion_pipeline_stores_chunks(tmp_path: Path, monkeypatch):
    from core.rag import ingestion

    stored_points: list = []

    async def fake_embed(chunks):
        return [[0.1] * ingestion.EMBEDDING_DIMENSION for _ in chunks]

    async def fake_topics(content: str):
        return ["Photosynthesis"]

    class FakeQdrant:
        async def get_collections(self):
            class Collections:
                collections = []

            return Collections()

        async def create_collection(self, **kwargs):
            return None

        async def upsert(self, collection_name, points):
            stored_points.extend(points)

    pdf_path = tmp_path / "sample.pdf"
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((72, 72), "Photosynthesis converts light energy.")
    doc.save(pdf_path)
    doc.close()

    monkeypatch.setattr(ingestion, "_embed_chunks", fake_embed)
    monkeypatch.setattr(ingestion, "extract_topics", fake_topics)

    metadata = ingestion.DocumentMetadata(
        doc_id="doc-1",
        course_name="Biology",
        chapter="Energy",
        user_id="demo",
    )

    result = await ingestion.ingest_document(
        str(pdf_path),
        metadata,
        FakeQdrant(),
    )

    assert result.total_chunks >= 1
    assert result.topics == ["Photosynthesis"]
    assert len(stored_points) == result.total_chunks
    assert stored_points[0].payload["doc_id"] == "doc-1"
