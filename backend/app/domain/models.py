"""FastAPI와 저장 기술에 독립적인 채팅 방 도메인 모델."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date


def default_room_title() -> str:
    """방 제목 기본값: '2026-01-01 밴드 연습 일정' 처럼 생성일 + 안내 문구."""
    return f"{date.today().isoformat()} 밴드 연습 일정"


@dataclass(frozen=True)
class Message:
    speaker: str
    text: str


@dataclass
class Room:
    id: str
    title: str = field(default_factory=default_room_title)
    messages: list[Message] = field(default_factory=list)

    def add_message(self, message: Message) -> None:
        self.messages.append(message)
