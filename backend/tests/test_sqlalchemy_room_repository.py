"""SqlAlchemyRoomRepository의 find/save 로직을 실제 DB 왕복으로 검증한다.

Postgres 대신 파일 기반 SQLite로 동일한 SQLAlchemy ORM 경로를 태워
저장·조회·메시지 순서·전체 갱신 동작을 확인한다.
"""

from pathlib import Path

from app.adapters.outbound.database import (  # pyright: ignore[reportMissingImports]
    create_session_factory,
)
from app.adapters.outbound.sqlalchemy_room_repository import (  # pyright: ignore[reportMissingImports]
    SqlAlchemyRoomRepository,
)
from app.domain.models import Message, Room  # pyright: ignore[reportMissingImports]


def _repository(tmp_path: Path) -> SqlAlchemyRoomRepository:
    db_path = tmp_path / "test.db"
    return SqlAlchemyRoomRepository(
        create_session_factory(f"sqlite:///{db_path}", create_tables=True)
    )


def test_find_returns_none_for_missing_room(tmp_path: Path):
    assert _repository(tmp_path).find("missing") is None


def test_save_then_find_preserves_messages_in_order(tmp_path: Path):
    repository = _repository(tmp_path)
    room = Room(
        id="room-1",
        messages=[
            Message(speaker="지수", text="화요일 가능해"),
            Message(speaker="에이전트", text="화요일 3시는 어때요?"),
        ],
    )

    repository.save(room)
    loaded = repository.find("room-1")

    assert loaded is not None
    assert loaded.id == "room-1"
    assert loaded.messages == room.messages


def test_save_overwrites_previous_state(tmp_path: Path):
    repository = _repository(tmp_path)
    repository.save(Room(id="room-1", messages=[Message(speaker="지수", text="첫 메시지")]))

    updated = Room(
        id="room-1",
        messages=[
            Message(speaker="지수", text="첫 메시지"),
            Message(speaker="민호", text="나도 돼"),
        ],
    )
    repository.save(updated)
    loaded = repository.find("room-1")

    assert loaded is not None
    assert loaded.messages == updated.messages
