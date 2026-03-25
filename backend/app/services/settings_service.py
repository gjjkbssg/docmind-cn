import json
from pathlib import Path

from app.core.config import ROOT_DIR, settings

SETTINGS_FILE = ROOT_DIR / 'backend/storage/config/settings.json'
DEFAULT_SETTINGS = {
    'deepseek_api_key': settings.deepseek_api_key,
    'deepseek_base_url': settings.deepseek_base_url,
    'model_name': settings.model_name,
    'embedding_api_key': '',
    'embedding_base_url': 'https://open.bigmodel.cn/api/paas/v4/embeddings',
    'embedding_model': 'embedding-3',
    'embedding_dimensions': 1024,
}


class SettingsService:
    def __init__(self) -> None:
        SETTINGS_FILE.parent.mkdir(parents=True, exist_ok=True)

    def get_settings(self) -> dict:
        if not SETTINGS_FILE.exists():
            return DEFAULT_SETTINGS.copy()
        data = json.loads(SETTINGS_FILE.read_text(encoding='utf-8'))
        return {
            'deepseek_api_key': data.get('deepseek_api_key', DEFAULT_SETTINGS['deepseek_api_key']),
            'deepseek_base_url': data.get('deepseek_base_url', DEFAULT_SETTINGS['deepseek_base_url']),
            'model_name': data.get('model_name', DEFAULT_SETTINGS['model_name']),
            'embedding_api_key': data.get('embedding_api_key', DEFAULT_SETTINGS['embedding_api_key']),
            'embedding_base_url': data.get('embedding_base_url', DEFAULT_SETTINGS['embedding_base_url']),
            'embedding_model': data.get('embedding_model', DEFAULT_SETTINGS['embedding_model']),
            'embedding_dimensions': data.get('embedding_dimensions', DEFAULT_SETTINGS['embedding_dimensions']),
        }

    def save_settings(self, payload: dict) -> dict:
        current = self.get_settings()
        sanitized = payload.copy()
        if not sanitized.get('deepseek_api_key'):
            sanitized['deepseek_api_key'] = current.get('deepseek_api_key', '')
        if not sanitized.get('embedding_api_key'):
            sanitized['embedding_api_key'] = current.get('embedding_api_key', '')
        current.update(sanitized)
        SETTINGS_FILE.write_text(json.dumps(current, ensure_ascii=False, indent=2), encoding='utf-8')
        return current
