"""일정 조율 애플리케이션이 사용하는 외부 모델 포트."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Protocol


@dataclass(frozen=True)
class ToolCall:
    id: str
    name: str
    arguments: dict[str, Any]


@dataclass(frozen=True)
class ToolResult:
    call_id: str
    output: dict[str, Any]


@dataclass(frozen=True)
class ModelTurn:
    text: str = ""
    tool_calls: tuple[ToolCall, ...] = ()


class AgentSession(Protocol):
    def next(self, tool_results: list[ToolResult] | None = None) -> ModelTurn:
        raise NotImplementedError


class AgentGateway(Protocol):
    def open_session(
        self,
        *,
        system_prompt: str,
        tools: list[dict[str, Any]],
        user_prompt: str,
    ) -> AgentSession:
        raise NotImplementedError
