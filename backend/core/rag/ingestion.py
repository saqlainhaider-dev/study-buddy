"""PDF/PPTX parse → chunk → embed → store pipeline (placeholder)."""


async def ingest_document(document_id: int, file_path: str) -> dict:
    """Parse, chunk, embed, and store a document in Qdrant."""
    return {"document_id": document_id, "chunks": 0, "status": "not_implemented"}
