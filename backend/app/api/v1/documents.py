from pathlib import Path
import uuid

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.models.chunk import Chunk
from app.models.document import Document
from app.services.document_processing_service import process_document_async
from app.services.vector_service import VectorService

router = APIRouter(prefix='/documents', tags=['documents'])
ALLOWED_TYPES = {'pdf', 'txt', 'md'}


@router.post('/upload')
async def upload_document(file: UploadFile = File(...), db: Session = Depends(get_db)):
    suffix = (file.filename or '').split('.')[-1].lower()
    if suffix not in ALLOWED_TYPES:
        raise HTTPException(status_code=400, detail='文件类型不支持')

    document_id = str(uuid.uuid4())
    target_dir = Path(settings.upload_dir) / document_id
    target_dir.mkdir(parents=True, exist_ok=True)
    target_path = target_dir / (file.filename or f'{document_id}.{suffix}')
    content = await file.read()
    target_path.write_bytes(content)

    document = Document(
        id=document_id,
        filename=file.filename or target_path.name,
        file_type=suffix,
        file_size=len(content),
        storage_path=str(target_path),
        status='processing',
        progress=0,
        current_step='uploading',
    )
    db.add(document)
    db.commit()

    process_document_async(document_id=document_id, file_path=str(target_path), file_type=suffix, filename=document.filename)

    return {
        'code': 0,
        'message': 'ok',
        'data': {
            'document_id': document.id,
            'name': document.filename,
            'file_type': document.file_type,
            'status': document.status,
            'progress': document.progress,
            'current_step': document.current_step,
            'created_at': document.created_at,
        },
    }


@router.get('')
def list_documents(db: Session = Depends(get_db)):
    items = db.query(Document).order_by(Document.created_at.desc()).all()
    return {
        'code': 0,
        'message': 'ok',
        'data': {
            'items': [
                {
                    'document_id': item.id,
                    'name': item.filename,
                    'file_type': item.file_type,
                    'status': item.status,
                    'progress': item.progress,
                    'current_step': item.current_step,
                    'chunk_count': item.chunk_count,
                    'error_message': item.error_message,
                    'created_at': item.created_at,
                }
                for item in items
            ]
        },
    }


@router.get('/{document_id}')
def get_document(document_id: str, db: Session = Depends(get_db)):
    item = db.query(Document).filter(Document.id == document_id).first()
    if not item:
        raise HTTPException(status_code=404, detail='文档不存在')
    return {
        'code': 0,
        'message': 'ok',
        'data': {
            'document_id': item.id,
            'name': item.filename,
            'file_type': item.file_type,
            'status': item.status,
            'progress': item.progress,
            'current_step': item.current_step,
            'chunk_count': item.chunk_count,
            'error_message': item.error_message,
            'created_at': item.created_at,
        },
    }


@router.delete('/{document_id}')
def delete_document(document_id: str, db: Session = Depends(get_db)):
    item = db.query(Document).filter(Document.id == document_id).first()
    if not item:
        raise HTTPException(status_code=404, detail='文档不存在')
    db.query(Chunk).filter(Chunk.document_id == document_id).delete()
    VectorService().delete_document(document_id)
    if item.storage_path:
        path = Path(item.storage_path)
        if path.exists():
            path.unlink()
        if path.parent.exists() and not any(path.parent.iterdir()):
            path.parent.rmdir()


@router.post('/{document_id}/reindex')
def reindex_document(document_id: str, db: Session = Depends(get_db)):
    item = db.query(Document).filter(Document.id == document_id).first()
    if not item:
        raise HTTPException(status_code=404, detail='文档不存在')

    path = Path(item.storage_path)
    if not path.exists():
        item.status = 'failed'
        item.current_step = 'failed'
        item.error_message = '原始文件不存在'
        db.commit()
        raise HTTPException(status_code=400, detail='原始文件不存在')

    db.query(Chunk).filter(Chunk.document_id == document_id).delete()
    VectorService().delete_document(document_id)
    item.status = 'processing'
    item.progress = 0
    item.current_step = 'uploading'
    item.chunk_count = 0
    item.error_message = None
    db.commit()

    process_document_async(document_id=document_id, file_path=str(path), file_type=item.file_type, filename=item.filename)

    return {
        'code': 0,
        'message': 'ok',
        'data': {
            'document_id': item.id,
            'name': item.filename,
            'file_type': item.file_type,
            'status': item.status,
            'progress': item.progress,
            'current_step': item.current_step,
            'created_at': item.created_at,
        },
    }
