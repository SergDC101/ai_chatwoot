from datetime import datetime
from typing import Optional, List
from uuid import UUID

from pydantic import BaseModel, Field, validator


class TokenResponse(BaseModel):
    id: int
    token: str
    name: str
    inbox_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class SourceBase(BaseModel):
    ch_name: str = Field(..., min_length=1, max_length=100, description="Название источника")
    bearer: str = Field(..., min_length=1, max_length=100, description="Токен")


class AvailableSourceNames(BaseModel):
    uuid: UUID
    ch_name: str
    bearer: str

    class Config:
        from_attributes = True


class SourceInDB(SourceBase):
    id: int
    uuid: UUID
    created_at: datetime

    class Config:
        from_attributes = True


class TokenSourcesNameResponse(BaseModel):
    token_chatwoot: str
    available_source_names: List[AvailableSourceNames]

    class Config:
        from_attributes = True
