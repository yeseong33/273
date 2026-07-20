"""로컬 schedule-agent 패키지를 백엔드 포트에 연결한다."""

from collections.abc import Sequence

from schedule_agent import run_agent  # pyright: ignore[reportMissingImports]

from ...domain.models import Message  # pyright: ignore[reportMissingImports]


class ScheduleAgentAdapter:
    def reply(self, messages: Sequence[Message]) -> str:
        transcript = [
            {"speaker": message.speaker, "text": message.text} for message in messages
        ]
        return run_agent(transcript)
