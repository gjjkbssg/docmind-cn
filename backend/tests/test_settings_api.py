from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_get_settings_returns_current_runtime_config():
    response = client.get('/api/v1/settings')
    assert response.status_code == 200
    data = response.json()['data']
    assert 'deepseek_api_key' in data
    assert 'deepseek_base_url' in data
    assert 'model_name' in data


def test_post_settings_persists_runtime_config():
    payload = {
        'deepseek_api_key': 'sk-test-value',
        'deepseek_base_url': 'https://api.deepseek.com',
        'model_name': 'deepseek-chat',
    }
    response = client.post('/api/v1/settings', json=payload)
    assert response.status_code == 200
    data = response.json()['data']
    assert data['deepseek_api_key'] == 'sk-test-value'
