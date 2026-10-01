from datetime import datetime
from typing import Optional, List
from uuid import UUID

from pydantic import BaseModel, Field


class TokenResponse(BaseModel):
    id: int
    token: str
    name: str
    inbox_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class WorkstationBase(BaseModel):
    external_token: UUID = Field(..., description="Внешний UUID токен рабочей станции")


class WorkstationInDB(WorkstationBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class AvailableWorkstation(BaseModel):
    """Рабочая станция, доступная для привязки к токену Chatwoot."""
    id: int
    external_token: UUID
    created_at: datetime

    class Config:
        from_attributes = True


class TokenWorkstationsResponse(BaseModel):
    token_chatwoot: str
    name: str
    available_workstations: List[AvailableWorkstation]

    class Config:
        from_attributes = True
