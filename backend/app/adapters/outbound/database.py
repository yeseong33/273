"""PostgreSQL 연결과 ORM 매핑. 도메인 모델과는 분리된 저장 기술 계층."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import (  # pyright: ignore[reportMissingImports]
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    create_engine,
    func,
)
from sqlalchemy.engine import Engine  # pyright: ignore[reportMissingImports]
from sqlalchemy.orm import (  # pyright: ignore[reportMissingImports]
    DeclarativeBase,
    Mapped,
    mapped_column,
    relationship,
    sessionmaker,
)


class Base(DeclarativeBase):
    pass


class TimestampMixin:
    """생성/수정/삭제 시각. 삭제는 soft-delete 용 nullable 컬럼이다."""

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )


class RoomRow(TimestampMixin, Base):
    __tablename__ = "rooms"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    messages: Mapped[list["MessageRow"]] = relationship(
        back_populates="room",
        order_by="MessageRow.ordinal, MessageRow.id",
        cascade="all, delete-orphan",
    )


class MessageRow(TimestampMixin, Base):
    __tablename__ = "messages"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    room_id: Mapped[str] = mapped_column(
        ForeignKey("rooms.id", ondelete="CASCADE"), index=True
    )
    ordinal: Mapped[int] = mapped_column(Integer)
    speaker: Mapped[str] = mapped_column(String(255))
    text: Mapped[str] = mapped_column(Text)
    room: Mapped[RoomRow] = relationship(back_populates="messages")


def create_session_factory(
    database_url: str, create_tables: bool = False
) -> sessionmaker:
    """DATABASE_URL로 엔진과 세션 팩토리를 만든다.

    운영 스키마는 Alembic 마이그레이션이 소유한다. 따라서 기본값은
    테이블을 자동 생성하지 않는다. create_tables=True 는 Alembic 이 없는
    테스트나 간단 스크립트용 편의 옵션이다.
    """
    engine = create_engine(database_url, pool_pre_ping=True)
    if create_tables:
        init_db(engine)
    return sessionmaker(engine, expire_on_commit=False)


def init_db(engine: Engine) -> None:
    """테이블이 없으면 생성한다 (테스트/스크립트용). 운영은 Alembic 사용."""
    Base.metadata.create_all(engine)
