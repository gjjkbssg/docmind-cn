from pydantic import BaseModel


class SearchRequest(BaseModel):
    query: str
    document_ids: list[str] | None = None
    top_k: int = 4
