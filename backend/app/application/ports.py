"""채팅 방 애플리케이션의 외부 경계."""

from abc import ABC, abstractmethod
from typing import Sequence

from ..domain.models import Message, Room  # pyright: ignore[reportMissingImports]


class RoomRepository(ABC):
    @abstractmethod
    def find(self, room_id: str) -> Room | None: ...

    @abstractmethod
    def save(self, room: Room) -> None: ...


class ScheduleAgent(ABC):
    @abstractmethod
    def reply(self, messages: Sequence[Message]) -> str: ...


class RoomUseCase(ABC):
    @abstractmethod
    def create_room(self) -> Room: ...

    @abstractmethod
    def get_messages(self, room_id: str) -> list[Message]: ...

    @abstractmethod
    def post_message(self, room_id: str, message: Message) -> Room: ...

    @abstractmethod
    def invoke_agent(self, room_id: str) -> tuple[Room, str]: ...
