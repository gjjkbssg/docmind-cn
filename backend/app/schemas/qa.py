from pydantic import BaseModel, Field


class AskRequest(BaseModel):
    question: str = Field(min_length=1)
    document_ids: list[str] = Field(min_length=1)
    top_k: int = 4


class CitationOut(BaseModel):
    document_id: str
    document_name: str
    chunk_id: str
    chunk_text: str
    page: int | None = None
    score: float


class AskResponse(BaseModel):
    answer: str
    sources: list[CitationOut]
