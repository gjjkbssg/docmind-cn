from app.services.embedding_service import EmbeddingService
from app.services.vector_service import VectorService


def test_embedding_similarity_is_higher_for_related_texts():
    query = EmbeddingService.embed_text('操作系统的核心功能')
    related = EmbeddingService.embed_text('操作系统的核心功能包括进程管理和内存管理')
    unrelated = EmbeddingService.embed_text('今天天气很好适合出去散步')

    related_score = VectorService.cosine_similarity(query, related)
    unrelated_score = VectorService.cosine_similarity(query, unrelated)

    assert related_score > unrelated_score


def test_normalized_score_is_non_negative():
    assert VectorService.normalize_score(0.0) >= 0
    assert VectorService.normalize_score(0.5) >= 0
    assert VectorService.normalize_score(1.5) >= 0
