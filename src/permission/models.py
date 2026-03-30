from sqlalchemy import Column, Integer, String, DateTime, func, ForeignKey, Text, CHAR, UniqueConstraint
from sqlalchemy.orm import relationship
from src.database import Base


class ChatwootToken(Base):
    __tablename__ = "chatwoot_tokens"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    token = Column(String(255), nullable=False, unique=True, index=True)
    name = Column(String(100), nullable=False)
    inbox_id = Column(Integer, nullable=False)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # Связь с таблицей token_source_relations
    sources = relationship(
        "TokenSourceRelation",
        back_populates="chatwoot_token",
        cascade="all, delete-orphan"
    )


class Source(Base):
    __tablename__ = "sources"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    uuid = Column(CHAR(36), nullable=False, unique=True, index=True)
    name = Column(String(100), nullable=False, unique=True, index=True)
    created_at = Column(DateTime, server_default=func.now())

    # Связь с таблицей token_source_relations
    chatwoot_tokens = relationship(
        "TokenSourceRelation",
        back_populates="source",
        cascade="all, delete-orphan"
    )


class TokenSourceRelation(Base):
    __tablename__ = "token_source_relations"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    token_id = Column(Integer, ForeignKey("chatwoot_tokens.id", ondelete="CASCADE"), nullable=False)
    source_id = Column(Integer, ForeignKey("sources.id", ondelete="CASCADE"), nullable=False)
    created_at = Column(DateTime, server_default=func.now())

    # Связи с таблицами
    chatwoot_token = relationship("ChatwootToken", back_populates="sources")
    source = relationship("Source", back_populates="chatwoot_tokens")

    # Уникальное ограничение
    __table_args__ = (
        UniqueConstraint('token_id', 'source_id', name='unique_token_source'),
    )

