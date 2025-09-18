from typing import Optional

from pydantic import BaseModel
from datetime import datetime

class UserOut(BaseModel):
    id: int
    discord_id: str | None = None
    discord_username: str | None = None
    is_admin: bool = False

    class Config:
        from_attributes = True

class BalanceOut(BaseModel):
    user_id: int
    balance: int

class DocumentOut(BaseModel):
    id: int
    original_filename: str
    mime: str
    size_bytes: int
    status: str
    created_at: datetime
    delete_after: datetime

    class Config:
        from_attributes = True

class DocumentDetailOut(DocumentOut):
    download_url: str | None = None
    text_excerpt: str | None = None
    word_count: int | None = None

class AnalysisOut(BaseModel):
    id: int
    document_id: int
    status: str
    created_at: datetime
    started_at: datetime | None = None
    completed_at: datetime | None = None

    class Config:
        from_attributes = True

class AnalysisDetailOut(AnalysisOut):
    scores_json: Optional[dict] = None
    error: Optional[str] = None