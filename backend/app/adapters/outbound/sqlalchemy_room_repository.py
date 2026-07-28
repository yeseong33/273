"""PostgreSQL(SQLAlchemy) 기반 방 저장소."""

from __future__ import annotations

from sqlalchemy.orm import sessionmaker  # pyright: ignore[reportMissingImports]

from ...application.ports import RoomRepository  # pyright: ignore[reportMissingImports]
from ...domain.models import Message, Room  # pyright: ignore[reportMissingImports]
from .database import (  # pyright: ignore[reportMissingImports]
    MessageRow,
    RoomRow,
)


class SqlAlchemyRoomRepository(RoomRepository):
    def __init__(self, session_factory: sessionmaker) -> None:
        self._session_factory = session_factory

    def find(self, room_id: str) -> Room | None:
        with self._session_factory() as session:
            room_row = session.get(RoomRow, room_id)
            if room_row is None:
                return None
            return Room(
                id=room_row.id,
                title=room_row.title,
                messages=[
                    Message(speaker=row.speaker, text=row.text)
                    for row in room_row.messages
                ],
            )

    def save(self, room: Room) -> None:
        with self._session_factory() as session:
            room_row = session.get(RoomRow, room.id)
            if room_row is None:
                room_row = RoomRow(id=room.id, title=room.title)
                session.add(room_row)
            else:
                room_row.title = room.title
                # 전체 상태를 다시 기록: 기존 메시지를 비우면
                # delete-orphan cascade가 삭제를 처리한다.
                room_row.messages.clear()
                session.flush()
            for ordinal, message in enumerate(room.messages):
                room_row.messages.append(
                    MessageRow(
                        ordinal=ordinal,
                        speaker=message.speaker,
                        text=message.text,
                    )
                )
            session.commit()
