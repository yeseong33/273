"""애플리케이션 포트와 어댑터 조립."""

from .adapters.outbound.memory_room_repository import (  # pyright: ignore[reportMissingImports]
    InMemoryRoomRepository,
)
from .adapters.outbound.schedule_agent_adapter import (  # pyright: ignore[reportMissingImports]
    ScheduleAgentAdapter,
)
from .application.ports import RoomUseCase  # pyright: ignore[reportMissingImports]
from .application.room_service import RoomService  # pyright: ignore[reportMissingImports]

_repository = InMemoryRoomRepository()
_room_service: RoomUseCase = RoomService(_repository, ScheduleAgentAdapter())


def get_room_service() -> RoomUseCase:
    return _room_service
