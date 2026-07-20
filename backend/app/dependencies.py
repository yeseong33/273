"""애플리케이션 포트와 어댑터 조립."""

from .adapters.outbound.memory_room_repository import (  # pyright: ignore[reportMissingImports]
    InMemoryRoomRepository,
)
from .adapters.outbound.schedule_agent_adapter import (  # pyright: ignore[reportMissingImports]
    ScheduleAgentAdapter,
)
from .application.room_service import RoomService  # pyright: ignore[reportMissingImports]

_repository = InMemoryRoomRepository()
_room_service = RoomService(_repository, ScheduleAgentAdapter())


def get_room_service() -> RoomService:
    return _room_service
