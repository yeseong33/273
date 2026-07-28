"""독립 실행되는 schedule-agent 서비스를 HTTP 로 호출하는 outbound adapter."""

import os
from collections.abc import Sequence

import httpx

from ...application.ports import ScheduleAgent  # pyright: ignore[reportMissingImports]
from ...domain.models import Message  # pyright: ignore[reportMissingImports]

DEFAULT_AGENT_URL = "http://localhost:9000"


class ScheduleAgentAdapter(ScheduleAgent):
    def __init__(self, base_url: str | None = None, timeout: float = 60.0) -> None:
        self._base_url = (
            base_url or os.environ.get("SCHEDULE_AGENT_URL", DEFAULT_AGENT_URL)
        ).rstrip("/")
        self._timeout = timeout

    def reply(self, messages: Sequence[Message]) -> str:
        transcript = [
            {"speaker": message.speaker, "text": message.text} for message in messages
        ]
        response = httpx.post(
            f"{self._base_url}/reply",
            json={"transcript": transcript},
            timeout=self._timeout,
        )
        response.raise_for_status()
        return response.json()["reply"]
