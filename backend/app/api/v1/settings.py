from fastapi import APIRouter

from app.schemas.settings import SettingsPayload
from app.services.settings_service import SettingsService

router = APIRouter(tags=['settings'])


@router.get('/settings')
def get_settings():
    return {'code': 0, 'message': 'ok', 'data': SettingsService().get_settings()}


@router.post('/settings')
def save_settings(payload: SettingsPayload):
    return {'code': 0, 'message': 'ok', 'data': SettingsService().save_settings(payload.model_dump())}
