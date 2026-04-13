import uuid
from typing import List, Optional, Dict, Any, Union
from uuid import UUID

from fastapi import HTTPException
from sqlalchemy import and_
from sqlalchemy.orm import Session
from starlette import status

from src.permission.models import Chatwoot, Workstation, TokenRelation
from src.permission.schemas import SourceInDB, TokenSourcesNameResponse

def get_tokens(db: Session, chatwoot_token: str = None):
    """Получить все токены и доступные им ИИ-агенты"""
    if not chatwoot_token:
        tokens = db.query(Chatwoot).all()

        # Формируем список всех токенов с их источниками
        all_tokens_data = []
        for token in tokens:
            workstations = (db.query(Workstation.ch_name, Workstation.bearer, Workstation.uuid)
                            .join(Workstation.token_relations)
                            .filter(TokenRelation.chatwoot_id == token.id)
                            .all())

            workstation = [{'ch_name': source[0], 'bearer': source[1], 'uuid': source[2]} for source in workstations]

            all_tokens_data.append({
                'token_chatwoot': token.token,
                'available_source_names': workstation
            })

        return []

    # Ищем конкретный токен по значению
    token = db.query(Chatwoot).filter(Chatwoot.token == chatwoot_token).first()
    if not token:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Токен '{chatwoot_token}' не найден."
        )

    # Получаем ID источников
    workstations = (db.query(Workstation.ch_name, Workstation.bearer, Workstation.uuid)
                    .join(Workstation.token_relations)
                    .filter(TokenRelation.chatwoot_id == token.id)
                    .all())

    workstation = [{'ch_name': source[0], 'bearer': source[1], 'uuid': source[2]} for source in workstations]
    return workstation

def get_chatwoot_token(db: Session,
                       chatwoot_token: str = None) -> List[TokenSourcesNameResponse]:
    """Получить все токены и доступные им ИИ-агенты"""
    if not chatwoot_token:
        tokens = db.query(Chatwoot).all()

        # Формируем список всех токенов с их источниками
        all_tokens_data = []
        for token in tokens:
            workstations = (db.query(Workstation.ch_name,Workstation.bearer, Workstation.uuid)
                            .join(Workstation.token_relations)
                            .filter(TokenRelation.chatwoot_id == token.id)
                            .all())

            workstation = [{'ch_name': source[0], 'bearer': source[1], 'uuid': source[2]} for source in workstations]

            all_tokens_data.append({
                'token_chatwoot': token.token,
                'available_source_names': workstation
            })

        return all_tokens_data

    # Ищем конкретный токен по значению
    token = db.query(Chatwoot).filter(Chatwoot.token == chatwoot_token).first()
    if not token:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Токен '{chatwoot_token}' не найден."
        )

    # Получаем ID источников
    workstations = (db.query(Workstation.ch_name,Workstation.bearer, Workstation.uuid)
                    .join(Workstation.token_relations)
                    .filter(TokenRelation.chatwoot_id == token.id)
                    .all())

    workstation = [{'ch_name': source[0], 'bearer': source[1], 'uuid': source[2]} for source in workstations]
    return [TokenSourcesNameResponse(
        token_chatwoot=token.token,
        available_source_names=workstation
    )]


def get_workstation_token(db: Session, uuid: Optional[str] = None) -> Union[List[Workstation], Optional[Workstation]]:
    # Если uuid пустой - возвращаем все записи
    if not uuid:
        sources = db.query(Workstation).all()
        return sources

    # Ищем конкретную запись по uuid
    source = db.query(Workstation).filter(Workstation.uuid == uuid).first()
    if not source:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Источник с uuid '{uuid}' не найден."
        )

    return [source]


def add_chatwoot_token(
        db: Session,
        token_value: str,
        inbox_id: int,
        inbox_name: str
):
    # Ищем токен по значению
    token = db.query(Chatwoot).filter(Chatwoot.token == token_value).first()

    if token:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Токен '{token_value}' уже существует в БД."
        )

    try:
        db_token = Chatwoot(
            name=inbox_name,
            token=token_value,
            inbox_id=inbox_id
        )
        db.add(db_token)
        db.commit()
        db.refresh(db_token)

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                            detail=f"Ошибка создания записи в БД '{str(e)}'")

    return Chatwoot(
        id=db_token.id,
        token=db_token.token,
        name=db_token.name,
        inbox_id=db_token.inbox_id,
        created_at=db_token.created_at,
        updated_at=db_token.updated_at
    )


def delete_chatwoot_token(
        db: Session,
        token_value: str,
):
    """Удалить токен СhatWoot"""
    token = db.query(Chatwoot).filter(Chatwoot.token == token_value).first()
    if not token:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Токен '{token_value}' не найден."
        )

    try:
        token = db.query(Chatwoot).filter(Chatwoot.token == token_value).first()

        db.delete(token)
        db.commit()
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                            detail=f"Ошибка удаления записи в БД '{str(e)}'")

    return {"success": True, "message": f"Токен '{token_value}' успешно удален."}


def add_workstation_token(
        db: Session,
        bearer_token: str,
        ch_name: str
) -> dict:
    """Создать новый источник"""
    try:
        source = Workstation(
            uuid=uuid.uuid4(),
            ch_name=ch_name,
            bearer=bearer_token
        )
        db.add(source)
        db.commit()
        db.refresh(source)

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                            detail=f"Ошибка создания записи в БД '{str(e)}'")

    return {
        "uuid": source.uuid,
    }


def delete_workstation_token(
        db: Session,
        token_value: str
):
    source = db.query(Workstation).filter(Workstation.uuid == token_value).first()

    if source is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"Источник '{token_value}' не найден.")

    try:
        source = db.query(Workstation).filter(Workstation.uuid == token_value).first()

        db.delete(source)
        db.commit()
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                            detail=f"Ошибка удаления записи в БД '{str(e)}'")

    return {"success": True, "message": f"Источник '{token_value}' успешно удален."}





def assign_sources_to_token(
        token_value: str,
        source_uuid: List[UUID],
        db: Session
) -> Dict[str, Any]:
    """Назначить несколько источников токену"""

    # Проверяем существование токена
    token = db.query(Chatwoot).filter(Chatwoot.token == token_value).first()
    if not token:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Токен {token_value} не найден в базе"
        )

    assigned = []
    failed = []

    for source in source_uuid:
        source_db = db.query(Workstation).filter(Workstation.uuid == str(source)).first()

        if not source_db:
            failed.append({
                "source_uuid": source,
                "error": "Данный источник не найден"
            })
            continue

        # Назначаем источник токену
        try:
            existing_relation = (db.query(TokenRelation)
                                 .filter(and_(TokenRelation.chatwoot_id == token.id,
                                              TokenRelation.workstation_id == source_db.id)
                                         )
                                 .first())
            if existing_relation:
                return existing_relation

            # Создаем новую связь
            relation = TokenRelation(
                chatwoot_id=token.id,
                workstation_id=source_db.id
            )
            db.add(relation)
            db.commit()
            db.refresh(relation)

            assigned.append({
                "source_id": source_db.id,
                "source_uuid": source_db.uuid,
                "source_name": source_db.ch_name,
                "relation_id": source_db.id
            })
        except Exception as e:
            failed.append({
                "source_uuid": source,
                "error": str(e)
            })

    return {
        "token_id": token.id,
        "token_name": token.name,
        "assigned": assigned,
        "failed": failed,
        "total_assigned": len(assigned),
        "total_failed": len(failed)
    }


def delete_sources_to_token(
        token_value: str,
        source_uuid: UUID,
        db: Session
):
    # Проверяем существование токена
    token = db.query(Chatwoot).filter(Chatwoot.token == token_value).first()
    if not token:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Токен {token_value} не найден в базе"
        )

    source = db.query(Workstation).filter(Workstation.uuid == str(source_uuid)).first()

    if source is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"Токен '{source_uuid}' не найден.")


    try:
        relation = db.query(TokenRelation).filter(and_(
            TokenRelation.chatwoot_id == token.id,
            TokenRelation.workstation_id == source.id
        )
        ).first()

        db.delete(relation)
        db.commit()
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                            detail=f"Ошибка удаления записи в БД '{str(e)}'")

    return {"success": True, "message": f"Источник '{str(source_uuid)}' успешно удален у токена '{token_value}'."}
