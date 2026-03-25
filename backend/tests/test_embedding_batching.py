from app.services.embedding_service import EmbeddingService


def test_extract_batch_embeddings_returns_all_vectors_in_order():
    payload = {
        'data': [
            {'embedding': [0.1, 0.2], 'index': 0},
            {'embedding': [0.3, 0.4], 'index': 1},
        ]
    }
    vectors = EmbeddingService.extract_batch_embeddings(payload)
    assert vectors == [[0.1, 0.2], [0.3, 0.4]]


def test_embed_texts_local_returns_same_count_as_inputs():
    vectors = EmbeddingService.embed_texts(['甲乙丙', '天气不错'], {'mode': 'local'})
    assert len(vectors) == 2
