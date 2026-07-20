"""채팅 방 애플리케이션의 외부 경계."""

from typing import Protocol, Sequence

from ..domain.models import Message, Room  # pyright: ignore[reportMissingImports]


class RoomRepository(Protocol):
    def find(self, room_id: str) -> Room | None: ...

    def save(self, room: Room) -> None: ...


class ScheduleAgent(Protocol):
    def reply(self, messages: Sequence[Message]) -> str: ...
