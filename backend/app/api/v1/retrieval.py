from fastapi import APIRouter

from app.schemas.retrieval import SearchRequest
from app.services.retrieval_service import RetrievalService

router = APIRouter(prefix='/retrieval', tags=['retrieval'])


@router.post('/search')
def search(payload: SearchRequest):
    service = RetrievalService()
    results = service.search(payload.query, top_k=payload.top_k, document_ids=payload.document_ids)
    return {'code': 0, 'message': 'ok', 'data': {'items': results}}
