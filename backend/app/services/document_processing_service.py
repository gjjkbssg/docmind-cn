import threading
import uuid
from pathlib import Path

from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.models.chunk import Chunk
from app.models.document import Document
from app.services.chunk_service import ChunkService
from app.services.parser_service import ParserService
from app.services.vector_service import VectorService


def process_document_async(document_id: str, file_path: str, file_type: str, filename: str) -> None:
    thread = threading.Thread(
        target=_process_document,
        args=(document_id, file_path, file_type, filename),
        daemon=True,
    )
    thread.start()


def _process_document(document_id: str, file_path: str, file_type: str, filename: str) -> None:
    db: Session = SessionLocal()
    try:
        document = db.query(Document).filter(Document.id == document_id).first()
        if not document:
            return

        document.status = 'processing'
        document.progress = 10
        document.current_step = 'parsing'
        db.commit()

        parsed = ParserService.parse(file_path, file_type)

        document.progress = 35
        document.current_step = 'chunking'
        db.commit()

        chunks = ChunkService.chunk(parsed)

        document.progress = 55
        document.current_step = 'embedding'
        db.commit()

        chunk_models = []
        for chunk in chunks:
            chunk_model = Chunk(
                id=str(uuid.uuid4()),
                document_id=document_id,
                document_name=filename,
                chunk_index=chunk['chunk_index'],
                text=chunk['text'],
                page_no=chunk['page_no'],
                start_offset=chunk['start_offset'],
                end_offset=chunk['end_offset'],
                embedding_id=str(uuid.uuid4()),
            )
            chunk_models.append(chunk_model)
        db.add_all(chunk_models)
        db.commit()

        VectorService().upsert_chunks(
            [
                {
                    'id': chunk.id,
                    'embedding_id': chunk.embedding_id,
                    'document_id': chunk.document_id,
                    'document_name': chunk.document_name,
                    'text': chunk.text,
                    'page_no': chunk.page_no,
                }
                for chunk in chunk_models
            ]
        )

        document.status = 'indexed'
        document.progress = 100
        document.current_step = 'done'
        document.chunk_count = len(chunk_models)
        document.error_message = None
        db.commit()
    except Exception as exc:
        document = db.query(Document).filter(Document.id == document_id).first()
        if document:
            document.status = 'failed'
            document.current_step = 'failed'
            document.error_message = str(exc)
            db.commit()
    finally:
        db.close()
