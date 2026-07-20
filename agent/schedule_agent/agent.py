"""일정 조율 에이전트의 기본 구성 진입점."""

from __future__ import annotations

from .adapters.anthropic import (  # pyright: ignore[reportMissingImports]
    AnthropicAgentGateway,
)
from .application.service import ScheduleCoordinator  # pyright: ignore[reportMissingImports]


def run_agent(transcript: list[dict[str, str]]) -> str:
    """단톡방 대화를 받아 기본 Anthropic 어댑터로 조율 응답을 생성한다."""
    return ScheduleCoordinator(AnthropicAgentGateway()).run(transcript)
