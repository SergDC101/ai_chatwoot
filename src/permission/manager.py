import uuid
from typing import List, Optional, Dict, Any, Union
from uuid import UUID

from fastapi import HTTPException
from sqlalchemy import and_
from sqlalchemy.orm import Session
from starlette import status

from src.database import SessionLocal
from src.permission.models import Chatwoot, Workstation, TokenRelation
from src.permission.schemas import WorkstationInDB, TokenWorkstationsResponse


def get_tokens(db: Session, pub_token: dict):
    """Получить все токены и доступные им агенты"""
    # Ищем конкретный токен по значению
    token = db.query(Chatwoot).filter(Chatwoot.token == pub_token['token_value']).first()
    if not token:
        add_chatwoot_token(db, pub_token['token_value'], pub_token['inbox_id'], pub_token['inbox_name'])
        return []

    # Получаем uuid агента
    workstations = (db.query(Workstation.id, Workstation.external_token, Workstation.created_at)
                    .join(Workstation.token_relations)
                    .filter(TokenRelation.chatwoot_id == token.id)
                    .all())

    workstation = [
        {'id': ws[0], 'external_token': ws[1], 'created_at': ws[2]}
        for ws in workstations
    ]
    return workstation

def get_chatwoot_by_external_token(
    db: Session,
    external_token: str,
) -> List[TokenWorkstationsResponse]:
    """Получить все токены Chatwoot, доступные рабочей станции по external_token"""

    # Ищем рабочую станцию по external_token
    workstation = (
        db.query(Workstation)
        .filter(Workstation.external_token == external_token)
        .first()
    )
    if not workstation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Рабочая станция с токеном '{external_token}' не найдена."
        )

    # Получаем все Chatwoot, связанные с этой рабочей станцией
    chatwoots = (
        db.query(Chatwoot)
        .join(TokenRelation, TokenRelation.chatwoot_id == Chatwoot.id)
        .filter(TokenRelation.workstation_id == workstation.id)
        .all()
    )

    result = []
    for chatwoot in chatwoots:
        workstations = (
            db.query(Workstation.id, Workstation.external_token, Workstation.created_at)
            .join(Workstation.token_relations)
            .filter(TokenRelation.chatwoot_id == chatwoot.id)
            .all()
        )

        workstation_list = [
            {'id': ws[0], 'external_token': ws[1], 'created_at': ws[2]}
            for ws in workstations
        ]

        result.append(TokenWorkstationsResponse(
            token_chatwoot=chatwoot.token,
            name=chatwoot.name,
            available_workstations=workstation_list,
        ))

    return result


def get_chatwoot_token(
    db: Session,
    chatwoot_token: str = None,
) -> List[TokenWorkstationsResponse]:
    """Получить все токены и доступные им агенты"""
    if not chatwoot_token:
        tokens = db.query(Chatwoot).all()

        all_tokens_data = []
        for token in tokens:
            workstations = (
                db.query(Workstation.id, Workstation.external_token, Workstation.created_at)
                .join(Workstation.token_relations)
                .filter(TokenRelation.chatwoot_id == token.id)
                .all()
            )

            workstation = [
                {'id': ws[0], 'external_token': ws[1], 'created_at': ws[2]}
                for ws in workstations
            ]

            all_tokens_data.append({
                'token_chatwoot': token.token,
                'name': token.name,
                'available_workstations': workstation,
            })

        return all_tokens_data

    # Ищем конкретный токен по значению
    token = db.query(Chatwoot).filter(Chatwoot.token == chatwoot_token).first()
    if not token:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Токен '{chatwoot_token}' не найден."
        )

    workstations = (
        db.query(Workstation.id, Workstation.external_token, Workstation.created_at)
        .join(Workstation.token_relations)
        .filter(TokenRelation.chatwoot_id == token.id)
        .all()
    )

    workstation = [
        {'id': ws[0], 'external_token': ws[1], 'created_at': ws[2]}
        for ws in workstations
    ]

    return [TokenWorkstationsResponse(
        token_chatwoot=token.token,
        name=token.name,
        available_workstations=workstation,
    )]


def get_workstation_token(db: Session,
                          external_token: Optional[str] = None
                          ) -> Union[List[Workstation], Optional[Workstation]]:
    """Получить агента по external_token или все сразу"""
    # Если external_token пустой - возвращаем все записи
    if not external_token:
        return db.query(Workstation).all()

    # Ищем конкретную запись по external_token
    workstation = db.query(Workstation).filter(Workstation.external_token == external_token).first()
    if not workstation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Рабочая станция с external_token '{external_token}' не найдена."
        )

    return [workstation]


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
    """Удалить токен ChatWoot"""
    token = db.query(Chatwoot).filter(Chatwoot.token == token_value).first()
    if not token:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Токен '{token_value}' не найден."
        )

    try:
        db.delete(token)
        db.commit()
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                            detail=f"Ошибка удаления записи в БД '{str(e)}'")

    return {"success": True, "message": f"Токен '{token_value}' успешно удален."}


def add_workstation_token(
        db: Session,
        external_token: UUID
) -> dict:
    """Регистрация нового агента.
    external_token обязателен к передаче."""
    try:
        workstation = Workstation(
            external_token=external_token
        )
        db.add(workstation)
        db.commit()
        db.refresh(workstation)

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                            detail=f"Ошибка создания записи в БД '{str(e)}'")

    return {
        "id": workstation.id,
        "external_token": workstation.external_token,
        "created_at": workstation.created_at,
    }


def delete_workstation_token(
        db: Session,
        token_value: str
):
    """Удалить агента по external_token"""
    source = db.query(Workstation).filter(Workstation.external_token == token_value).first()

    if source is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"Рабочая станция '{token_value}' не найдена.")

    try:
        db.delete(source)
        db.commit()
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                            detail=f"Ошибка удаления записи в БД '{str(e)}'")

    return {"success": True, "message": f"Рабочая станция '{token_value}' успешно удалена."}


def assign_sources_to_token(
        token_value: str,
        workstation_uuid: List[UUID],
        db: Session
) -> Dict[str, Any]:
    """Назначить агента к источнику сhatwoot"""

    # Проверяем существование токена
    token = db.query(Chatwoot).filter(Chatwoot.token == token_value).first()
    if not token:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Токен {token_value} не найден в базе"
        )

    assigned = []
    failed = []

    for workstation in workstation_uuid:
        workstation_db = (db.query(Workstation)
                     .filter(Workstation.external_token == str(workstation))
                     .first())

        if not workstation_db:
            failed.append({
                "source_uuid": str(workstation),
                "error": "Данный агент не найдена"
            })
            continue

        try:
            existing_relation = (db.query(TokenRelation)
                                 .filter(and_(TokenRelation.chatwoot_id == token.id,
                                              TokenRelation.workstation_id == workstation_db.id)
                                         )
                                 .first())
            if existing_relation:
                assigned.append({
                    "workstation_id": workstation_db.id,
                    "workstation_uuid": str(workstation_db.external_token),
                    "relation_id": existing_relation.id,
                    "note": "Связь уже существует"
                })
                continue

            # Создаем новую связь
            relation = TokenRelation(
                chatwoot_id=token.id,
                workstation_id=workstation_db.id
            )
            db.add(relation)
            db.commit()
            db.refresh(relation)

            assigned.append({
                "source_id": workstation_db.id,
                "source_uuid": str(workstation_db.external_token),
                "relation_id": relation.id
            })
        except Exception as e:
            db.rollback()
            failed.append({
                "source_uuid": str(workstation),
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
    """Удалить связь между источником Chatwoot и агентом"""
    # Проверяем существование токена
    token = db.query(Chatwoot).filter(Chatwoot.token == token_value).first()
    if not token:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Токен {token_value} не найден в базе"
        )

    workstation = (db.query(Workstation)
              .filter(Workstation.external_token == str(source_uuid))
              .first())

    if workstation is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Агент '{source_uuid}' не найдена."
        )

    relation = db.query(TokenRelation).filter(and_(
        TokenRelation.chatwoot_id == token.id,
        TokenRelation.workstation_id == workstation.id
    )).first()

    if relation is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Связь между источником '{token_value}' и агентом '{source_uuid}' не найдена."
        )

    try:
        db.delete(relation)
        db.commit()
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                            detail=f"Ошибка удаления записи в БД '{str(e)}'")

    return {
        "success": True,
        "message": f"Агент '{str(source_uuid)}' успешно отвязана от источника '{token_value}'."
    }


if __name__ == '__main__':
    db = SessionLocal()
    print(get_tokens(db, "J5AfrduqTxcE3EQdZrTMJm72"))