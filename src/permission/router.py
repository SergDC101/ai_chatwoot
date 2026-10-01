from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from src.auth.manager import get_current_user
from src.auth.models import User
from src.database import get_db
from src.permission.manager import (
    add_chatwoot_token,
    add_workstation_token,
    assign_sources_to_token,
    get_chatwoot_token,
    delete_sources_to_token,
    get_workstation_token,
    delete_chatwoot_token,
    delete_workstation_token, get_chatwoot_by_external_token,
)
from src.permission.schemas import (
    TokenResponse,
    WorkstationInDB,
    TokenWorkstationsResponse,
)

router = APIRouter()


@router.get("/chatwoot/", tags=["Chatwoot"])
def get_chatwoot(
        token_value: Optional[str] = None,
        db: Session = Depends(get_db),
        # current_user: User = Depends(get_current_user)
) -> List[TokenWorkstationsResponse]:
    return get_chatwoot_token(db, token_value)

@router.get("/chatwoot/external/{external_token}", tags=["Chatwoot"])
def get_by_external_token(
        external_token: Optional[str] = None,
        db: Session = Depends(get_db),
        # current_user: User = Depends(get_current_user)
) -> List[TokenWorkstationsResponse]:
    return get_chatwoot_by_external_token(db, external_token)

@router.post("/chatwoot/", tags=["Chatwoot"])
def add_chatwoot(
        token_value: str,
        inbox_id: int,
        inbox_name: str,
        db: Session = Depends(get_db),
        # current_user: User = Depends(get_current_user)
) -> TokenResponse:
    return add_chatwoot_token(db, token_value, inbox_id, inbox_name)


@router.delete("/chatwoot/", tags=["Chatwoot"])
def remove_chatwoot(
        token_value: str,
        db: Session = Depends(get_db),
        # current_user: User = Depends(get_current_user)
):
    return delete_chatwoot_token(db, token_value)


@router.get("/workstation/", tags=["AI Workstation"])
def get_workstation(
        external_token: Optional[UUID] = Query(None, description="UUID рабочей станции"),
        db: Session = Depends(get_db),
        # current_user: User = Depends(get_current_user)
) -> List[WorkstationInDB]:
    return get_workstation_token(db, str(external_token) if external_token else None)


@router.post("/workstation/", tags=["AI Workstation"])
def add_workstation(
        external_token: Optional[UUID] = None,
        db: Session = Depends(get_db),
        # current_user: User = Depends(get_current_user)
) -> dict:
    """
    Создать новую рабочую станцию.
    Если external_token не передан — будет сгенерирован автоматически.
    """
    return add_workstation_token(db, external_token)


@router.delete("/workstation", tags=["AI Workstation"])
def remove_workstation(
        external_token: UUID = Query(..., description="UUID рабочей станции"),
        db: Session = Depends(get_db),
        # current_user: User = Depends(get_current_user)
):
    return delete_workstation_token(db, str(external_token))


@router.post("/relations", tags=["Доступы"])
def add_relations(
        token_value: str,
        source_uuid: List[UUID],
        db: Session = Depends(get_db),
        # current_user: User = Depends(get_current_user)
):
    return assign_sources_to_token(token_value, source_uuid, db)


@router.delete("/relations", tags=["Доступы"])
def delete_relations(
        token_value: str,
        source_uuid: UUID,
        db: Session = Depends(get_db),
        # current_user: User = Depends(get_current_user)
):
    return delete_sources_to_token(token_value, source_uuid, db)