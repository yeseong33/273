"""외부 LLM SDK에 독립적인 일정 조율 애플리케이션 서비스."""

from __future__ import annotations

from dataclasses import asdict
from typing import Any

from .model_port import AgentGateway, ToolResult
from ..schedule import find_common_slots

MAX_TOOL_TURNS = 5

SYSTEM_PROMPT = """당신은 단톡방에서 여러 명의 일정을 조율하는 에이전트다.

역할:
1. 대화 전체를 읽고 각 참석자가 언제 되고 안 되는지 파악한다.
2. 후보 시간 슬롯을 정하고, 전원이 가능한 시간을 찾을 때는 반드시 find_common_slots 도구를 호출한다.
   - 시간 겹침 계산을 머릿속으로 하지 말고 도구에 맡겨라.
3. 정보가 부족하면(예: 아직 답 안 한 사람) 되묻는다.
4. 전원 가능한 시간이 있으면 그 시간을 제안하고 확정 여부를 묻는다.

규칙:
- 슬롯 라벨은 "화 15:00-16:00" 처럼 요일+시간으로 일관되게 표기한다.
- 한국어로, 간결하고 친근하게 답한다.
- 확정 전에는 임의로 일정을 잡지 말고 사람들에게 확인을 구한다.
"""

TOOLS: list[dict[str, Any]] = [
    {
        "name": "find_common_slots",
        "description": (
            "참석자 전원이 가능한 시간 슬롯을 계산한다. "
            "대화에서 파악한 각 참석자의 가능 슬롯을 넘기면 교집합을 돌려준다."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "participants": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "조율 대상 참석자 이름 목록",
                },
                "candidate_slots": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "검토할 후보 슬롯 라벨 목록 (예: '화 15:00-16:00')",
                },
                "availability": {
                    "type": "object",
                    "description": "참석자 이름 -> 그 사람이 가능한 슬롯 라벨 목록",
                    "additionalProperties": {
                        "type": "array",
                        "items": {"type": "string"},
                    },
                },
            },
            "required": ["participants", "candidate_slots", "availability"],
        },
    }
]


class ScheduleCoordinator:
    def __init__(self, gateway: AgentGateway) -> None:
        self._gateway = gateway

    def run(self, transcript: list[dict[str, str]]) -> str:
        conversation = "\n".join(
            f"{message['speaker']}: {message['text']}" for message in transcript
        )
        session = self._gateway.open_session(
            system_prompt=SYSTEM_PROMPT,
            tools=TOOLS,
            user_prompt=f"[단톡방 대화]\n{conversation}\n\n위 대화를 보고 일정을 조율해줘.",
        )

        tool_results: list[ToolResult] | None = None
        for _ in range(MAX_TOOL_TURNS):
            turn = session.next(tool_results)
            if not turn.tool_calls:
                return turn.text.strip()

            tool_results = [
                ToolResult(call_id=call.id, output=self._run_tool(call.name, call.arguments))
                for call in turn.tool_calls
            ]

        return "일정 조율에 시간이 더 필요해요. 조금 더 정보를 알려주세요."

    @staticmethod
    def _run_tool(name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        if name != "find_common_slots":
            raise ValueError(f"Unknown tool: {name}")

        result = find_common_slots(
            participants=arguments["participants"],
            candidate_slots=arguments["candidate_slots"],
            availability=arguments["availability"],
        )
        return {
            "full_match": result.full_match,
            "per_slot": [asdict(status) for status in result.per_slot],
        }
