from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class DocumentOut(BaseModel):
    document_id: str
    name: str
    file_type: str
    status: str
    chunk_count: int
    created_at: Optional[datetime] = None


class DocumentsListOut(BaseModel):
    items: list[DocumentOut]
