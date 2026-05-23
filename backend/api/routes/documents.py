from fastapi import APIRouter, UploadFile

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("/upload")
async def upload_document(file: UploadFile):
  return {"message": "Document upload endpoint — coming soon", "filename": file.filename}


@router.get("/")
async def list_documents():
  return {"documents": []}


@router.get("/{document_id}")
async def get_document(document_id: int):
  return {"id": document_id, "status": "placeholder"}
