"""애플리케이션 포트와 어댑터 조립."""

import os

from .adapters.outbound.memory_room_repository import (  # pyright: ignore[reportMissingImports]
    InMemoryRoomRepository,
)
from .adapters.outbound.schedule_agent_adapter import (  # pyright: ignore[reportMissingImports]
    ScheduleAgentAdapter,
)
from .adapters.outbound.sqlalchemy_room_repository import (  # pyright: ignore[reportMissingImports]
    SqlAlchemyRoomRepository,
)
from .application.ports import RoomRepository, RoomUseCase  # pyright: ignore[reportMissingImports]
from .application.room_service import RoomService  # pyright: ignore[reportMissingImports]


def _build_repository() -> RoomRepository:
    """DATABASE_URL이 있으면 PostgreSQL, 없으면 인메모리 저장소를 쓴다."""
    database_url = os.environ.get("DATABASE_URL")
    if database_url:
        from .adapters.outbound.database import (  # pyright: ignore[reportMissingImports]
            create_session_factory,
        )

        return SqlAlchemyRoomRepository(create_session_factory(database_url))
    return InMemoryRoomRepository()


_repository = _build_repository()
_room_service: RoomUseCase = RoomService(_repository, ScheduleAgentAdapter())


def get_room_service() -> RoomUseCase:
    return _room_service
