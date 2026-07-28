"""프로토타입용 인메모리 방 저장소."""

from ...application.ports import RoomRepository  # pyright: ignore[reportMissingImports]
from ...domain.models import Room  # pyright: ignore[reportMissingImports]


class InMemoryRoomRepository(RoomRepository):
    def __init__(self) -> None:
        self._rooms: dict[str, Room] = {}

    def find(self, room_id: str) -> Room | None:
        return self._rooms.get(room_id)

    def save(self, room: Room) -> None:
        self._rooms[room.id] = room
