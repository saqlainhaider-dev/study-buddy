import os

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.routes import assessments, chat, documents, learning
from config import get_settings
from core.rag.vector_store import vector_store
from database import engine, Base
from models.schemas import HealthResponse

settings = get_settings()


def configure_langsmith() -> None:
  """Set LangSmith environment variables from pydantic-settings."""
  if settings.langsmith_tracing and settings.langsmith_api_key:
    os.environ["LANGCHAIN_TRACING_V2"] = "true"
    os.environ["LANGCHAIN_API_KEY"] = settings.langsmith_api_key
    os.environ["LANGCHAIN_PROJECT"] = settings.langsmith_project
    os.environ["LANGCHAIN_ENDPOINT"] = settings.langsmith_endpoint


@asynccontextmanager
async def lifespan(app: FastAPI):
  configure_langsmith()
  async with engine.begin() as conn:
    await conn.run_sync(Base.metadata.create_all)
  yield


app = FastAPI(
  title=settings.app_name,
  version="0.1.0",
  lifespan=lifespan,
)

app.add_middleware(
  CORSMiddleware,
  allow_origins=settings.cors_origins,
  allow_credentials=True,
  allow_methods=["*"],
  allow_headers=["*"],
)

app.include_router(documents.router, prefix="/api")
app.include_router(assessments.router, prefix="/api")
app.include_router(chat.router, prefix="/api")
app.include_router(learning.router, prefix="/api")


@app.get("/health", response_model=HealthResponse)
async def health():
  qdrant_ok = await vector_store.health_check()
  return HealthResponse(
    status="ok",
    qdrant="connected" if qdrant_ok else "disconnected",
  )
