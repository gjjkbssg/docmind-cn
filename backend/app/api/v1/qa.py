from fastapi import APIRouter, HTTPException
import httpx

from app.schemas.qa import AskRequest
from app.services.qa_service import QAService

router = APIRouter(prefix='/qa', tags=['qa'])


@router.post('/ask')
async def ask_question(payload: AskRequest):
    try:
        result = await QAService().ask(payload.question, payload.document_ids, payload.top_k)
    except httpx.HTTPStatusError as exc:
        detail = exc.response.text or '模型调用失败'
        raise HTTPException(status_code=502, detail=detail) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail='问答失败') from exc
    return {'code': 0, 'message': 'ok', 'data': result}
