"""채팅 방 유스케이스."""

from __future__ import annotations

import uuid
from collections.abc import Callable

from ..domain.exceptions import (  # pyright: ignore[reportMissingImports]
    RoomNotFoundError,
)
from ..domain.models import Message, Room  # pyright: ignore[reportMissingImports]
from .ports import RoomRepository, RoomUseCase, ScheduleAgent

AGENT_NAME = "에이전트"


class RoomService(RoomUseCase):
    def __init__(
        self,
        repository: RoomRepository,
        agent: ScheduleAgent,
        id_factory: Callable[[], str] | None = None,
    ) -> None:
        self._repository = repository
        self._agent = agent
        self._id_factory = id_factory or (lambda: uuid.uuid4().hex[:8])

    def create_room(self) -> Room:
        room = Room(id=self._id_factory())
        self._repository.save(room)
        return room

    def get_messages(self, room_id: str) -> list[Message]:
        return list(self._get_room(room_id).messages)

    def post_message(self, room_id: str, message: Message) -> Room:
        room = self._get_room(room_id)
        room.add_message(message)
        self._repository.save(room)
        return room

    def invoke_agent(self, room_id: str) -> tuple[Room, str]:
        room = self._get_room(room_id)
        reply_text = self._agent.reply(room.messages)
        room.add_message(Message(speaker=AGENT_NAME, text=reply_text))
        self._repository.save(room)
        return room, reply_text

    def _get_room(self, room_id: str) -> Room:
        room = self._repository.find(room_id)
        if room is None:
            raise RoomNotFoundError(room_id)
        return room
