from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.documents import router as documents_router
from app.api.v1.qa import router as qa_router
from app.api.v1.retrieval import router as retrieval_router
from app.api.v1.settings import router as settings_router
from app.api.v1.system import router as system_router
from app.core.config import settings
from app.core.database import Base, engine, ensure_document_columns
from app.models import Chunk, Document

for path in [settings.upload_dir, settings.chroma_persist_dir, Path(settings.sqlite_path).parent]:
    Path(path).mkdir(parents=True, exist_ok=True)

Base.metadata.create_all(bind=engine)
ensure_document_columns()

app = FastAPI(title="docmind-cn", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(system_router, prefix="/api/v1")
app.include_router(settings_router, prefix="/api/v1")
app.include_router(documents_router, prefix="/api/v1")
app.include_router(retrieval_router, prefix="/api/v1")
app.include_router(qa_router, prefix="/api/v1")
