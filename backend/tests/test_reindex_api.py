from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_reindex_existing_document_returns_processing_state():
    upload_response = client.post(
        '/api/v1/documents/upload',
        files={'file': ('reindex_test.txt', '这是用于重建索引的测试文档。', 'text/plain')},
    )
    document_id = upload_response.json()['data']['document_id']

    response = client.post(f'/api/v1/documents/{document_id}/reindex')

    assert response.status_code == 200
    data = response.json()['data']
    assert data['document_id'] == document_id
    assert data['status'] == 'processing'
    assert data['progress'] == 0
