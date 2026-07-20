"""FastAPI와 저장 기술에 독립적인 채팅 방 도메인 모델."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Message:
    speaker: str
    text: str


@dataclass
class Room:
    id: str
    messages: list[Message] = field(default_factory=list)

    def add_message(self, message: Message) -> None:
        self.messages.append(message)
