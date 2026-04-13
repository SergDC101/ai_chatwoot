from sqlalchemy import Column, Integer, String, DateTime, func, ForeignKey, Text, CHAR, UniqueConstraint, Index
from sqlalchemy.orm import relationship
from src.database import Base


class Chatwoot(Base):
    __tablename__ = "chatwoot"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    token = Column(String(255), nullable=False, unique=True, index=True)
    name = Column(String(100), nullable=False)
    inbox_id = Column(Integer, nullable=False)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # Связь с таблицей token_source_relations
    token_relations  = relationship(
        "TokenRelation",
        back_populates="chatwoot",
        cascade="all, delete-orphan"
    )


class Workstation(Base):
    __tablename__ = "workstation"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    uuid = Column(CHAR(36), nullable=False, unique=True, index=True)
    ch_name = Column(String(100), nullable=False, unique=True, index=True)
    bearer = Column(String(100), nullable=False, index=True)
    created_at = Column(DateTime, server_default=func.now())

    # Связь с таблицей token_source_relations
    token_relations  = relationship(
        "TokenRelation",
        back_populates="workstation",
        cascade="all, delete-orphan"
    )


class TokenRelation(Base):
    __tablename__ = "token_relation"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    chatwoot_id = Column(Integer, ForeignKey("chatwoot.id", ondelete="CASCADE"), nullable=False)
    workstation_id = Column(Integer, ForeignKey("workstation.id", ondelete="CASCADE"), nullable=False)
    created_at = Column(DateTime, server_default=func.now())

    # Связи с таблицами
    chatwoot = relationship("Chatwoot", back_populates="token_relations")
    workstation = relationship("Workstation", back_populates="token_relations")

    # Уникальное ограничение
    __table_args__ = (
        Index('unique_token_source', 'chatwoot_id', 'workstation_id', unique=True),
    )
