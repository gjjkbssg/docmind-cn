from chromadb import PersistentClient

from app.core.config import settings
from app.services.embedding_service import EmbeddingService
from app.services.settings_service import SettingsService


class VectorService:
    def __init__(self) -> None:
        self.client = PersistentClient(path=settings.chroma_persist_dir)
        self.collection = self.client.get_or_create_collection(name='docmind_chunks')

    @staticmethod
    def cosine_similarity(left: list[float], right: list[float]) -> float:
        return sum(a * b for a, b in zip(left, right))

    @staticmethod
    def normalize_score(distance: float) -> float:
        return max(0.0, 1.0 / (1.0 + distance))

    def upsert_chunks(self, chunks: list[dict]) -> None:
        if not chunks:
            return
        runtime_config = EmbeddingService.get_runtime_config(SettingsService().get_settings())
        embeddings = EmbeddingService.embed_texts([chunk['text'] for chunk in chunks], runtime_config)
        self.collection.upsert(
            ids=[chunk['embedding_id'] for chunk in chunks],
            documents=[chunk['text'] for chunk in chunks],
            embeddings=embeddings,
            metadatas=[
                {
                    'document_id': chunk['document_id'],
                    'document_name': chunk['document_name'],
                    'chunk_id': chunk['id'],
                    'page_no': chunk['page_no'] if chunk['page_no'] is not None else -1,
                }
                for chunk in chunks
            ],
        )

    def search(self, query: str, top_k: int = 4, document_ids: list[str] | None = None) -> list[dict]:
        where = {'document_id': {'$in': document_ids}} if document_ids else None
        runtime_config = EmbeddingService.get_runtime_config(SettingsService().get_settings())
        result = self.collection.query(
            query_embeddings=[EmbeddingService.embed_text(query, runtime_config)],
            n_results=top_k,
            where=where,
        )
        items: list[dict] = []
        for idx, metadata in enumerate(result.get('metadatas', [[]])[0]):
            distance = result['distances'][0][idx] if result.get('distances') else 0.0
            items.append(
                {
                    'embedding_id': result['ids'][0][idx],
                    'chunk_text': result['documents'][0][idx],
                    'score': self.normalize_score(float(distance)),
                    'metadata': metadata,
                }
            )
        return items

    def delete_document(self, document_id: str) -> None:
        self.collection.delete(where={'document_id': document_id})
