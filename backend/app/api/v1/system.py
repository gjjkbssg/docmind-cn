from fastapi import APIRouter

router = APIRouter(tags=['system'])


@router.get('/health')
def health_check():
    return {'code': 0, 'message': 'ok', 'data': {'status': 'healthy'}}
