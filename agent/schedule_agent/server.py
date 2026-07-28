"""일정 조율 에이전트를 독립 HTTP 서비스로 노출한다.

backend 는 이 서비스를 HTTP 로 호출한다(in-process 임포트 아님).
실행: `uvicorn schedule_agent.server:app`
"""

from __future__ import annotations

from fastapi import FastAPI
from pydantic import BaseModel

from .agent import run_agent


class TranscriptMessage(BaseModel):
    speaker: str
    text: str


class ReplyRequest(BaseModel):
    transcript: list[TranscriptMessage]


class ReplyResponse(BaseModel):
    reply: str


def create_app() -> FastAPI:
    application = FastAPI(title="일정 조율 에이전트 서비스")

    @application.post("/reply")
    def reply(request: ReplyRequest) -> ReplyResponse:
        transcript = [
            {"speaker": message.speaker, "text": message.text}
            for message in request.transcript
        ]
        return ReplyResponse(reply=run_agent(transcript))

    return application


app = create_app()
