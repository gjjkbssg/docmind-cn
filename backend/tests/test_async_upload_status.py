from io import BytesIO

from fastapi.testclient import TestClient

from app.main import app
from app.services.settings_service import SettingsService

client = TestClient(app)


def test_upload_returns_processing_status_with_progress_metadata():
    SettingsService().save_settings(
        {
            'deepseek_api_key': '',
            'deepseek_base_url': 'https://api.deepseek.com',
            'model_name': 'deepseek-chat',
            'embedding_api_key': '',
            'embedding_base_url': 'https://open.bigmodel.cn/api/paas/v4/embeddings',
            'embedding_model': 'embedding-3',
            'embedding_dimensions': 1024,
        }
    )
    response = client.post(
        '/api/v1/documents/upload',
        files={'file': ('async_test.txt', BytesIO('这是一个异步索引用测试文档。'.encode('utf-8')), 'text/plain')},
    )

    assert response.status_code == 200
    data = response.json()['data']
    assert data['status'] == 'processing'
    assert data['progress'] == 0
    assert data['current_step'] == 'uploading'
