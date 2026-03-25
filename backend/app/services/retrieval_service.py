from app.services.vector_service import VectorService


class RetrievalService:
    def __init__(self) -> None:
        self.vector_service = VectorService()

    def search(self, query: str, top_k: int, document_ids: list[str] | None = None) -> list[dict]:
        return self.vector_service.search(query=query, top_k=top_k, document_ids=document_ids)
