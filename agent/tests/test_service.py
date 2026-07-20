from schedule_agent.application.model_port import (  # pyright: ignore[reportMissingImports]
    ModelTurn,
    ToolCall,
    ToolResult,
)
from schedule_agent.application.service import (  # pyright: ignore[reportMissingImports]
    ScheduleCoordinator,
)


class FakeSession:
    def __init__(self, turns: list[ModelTurn]) -> None:
        self.turns = turns
        self.received_results: list[list[ToolResult] | None] = []

    def next(self, tool_results: list[ToolResult] | None = None) -> ModelTurn:
        self.received_results.append(tool_results)
        return self.turns.pop(0)


class FakeGateway:
    def __init__(self, session: FakeSession) -> None:
        self.session = session
        self.user_prompt = ""

    def open_session(self, *, system_prompt, tools, user_prompt):
        self.user_prompt = user_prompt
        return self.session


def test_returns_model_reply_without_tool_call():
    session = FakeSession([ModelTurn(text="  가능한 시간을 알려주세요.  ")])
    gateway = FakeGateway(session)

    reply = ScheduleCoordinator(gateway).run(
        [{"speaker": "지수", "text": "화요일 가능해"}]
    )

    assert reply == "가능한 시간을 알려주세요."
    assert "지수: 화요일 가능해" in gateway.user_prompt
    assert session.received_results == [None]


def test_executes_common_slot_tool_and_returns_follow_up_reply():
    session = FakeSession(
        [
            ModelTurn(
                tool_calls=(
                    ToolCall(
                        id="tool-1",
                        name="find_common_slots",
                        arguments={
                            "participants": ["지수", "민호"],
                            "candidate_slots": ["화 15:00-16:00"],
                            "availability": {
                                "지수": ["화 15:00-16:00"],
                                "민호": ["화 15:00-16:00"],
                            },
                        },
                    ),
                )
            ),
            ModelTurn(text="화요일 3시는 모두 가능해요."),
        ]
    )

    reply = ScheduleCoordinator(FakeGateway(session)).run([])

    assert reply == "화요일 3시는 모두 가능해요."
    tool_results = session.received_results[1]
    assert tool_results is not None
    assert tool_results[0].call_id == "tool-1"
    assert tool_results[0].output["full_match"] == ["화 15:00-16:00"]
