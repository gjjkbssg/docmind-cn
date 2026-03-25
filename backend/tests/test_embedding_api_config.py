from app.services.embedding_service import EmbeddingService


def test_get_runtime_embedding_config_prefers_saved_settings():
    config = {
        'embedding_api_key': 'embed-key',
        'embedding_base_url': 'https://open.bigmodel.cn/api/paas/v4/embeddings',
        'embedding_model': 'embedding-3',
        'embedding_dimensions': 1024,
    }
    runtime = EmbeddingService.get_runtime_config(config)
    assert runtime['api_key'] == 'embed-key'
    assert runtime['base_url'] == 'https://open.bigmodel.cn/api/paas/v4/embeddings'
    assert runtime['model'] == 'embedding-3'
    assert runtime['dimensions'] == 1024


def test_get_runtime_embedding_config_falls_back_to_local_embedding_when_missing_key():
    runtime = EmbeddingService.get_runtime_config({})
    assert runtime['mode'] == 'local'
