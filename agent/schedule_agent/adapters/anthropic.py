"""Anthropic SDK를 일정 조율 모델 포트에 연결하는 outbound adapter."""

from __future__ import annotations

import json
import os
from typing import Any, cast

import anthropic
from anthropic.types import MessageParam, ToolUnionParam

from ..application.model_port import (  # pyright: ignore[reportMissingImports]
    AgentGateway,
    AgentSession,
    ModelTurn,
    ToolCall,
    ToolResult,
)

DEFAULT_MODEL = "claude-sonnet-4-6"


class AnthropicAgentGateway(AgentGateway):
    def __init__(self, model: str | None = None) -> None:
        self._model = model or os.environ.get("SCHEDULE_AGENT_MODEL", DEFAULT_MODEL)

    def open_session(
        self,
        *,
        system_prompt: str,
        tools: list[dict[str, Any]],
        user_prompt: str,
    ) -> AgentSession:
        return AnthropicAgentSession(
            client=anthropic.Anthropic(),
            model=self._model,
            system_prompt=system_prompt,
            tools=tools,
            user_prompt=user_prompt,
        )


class AnthropicAgentSession(AgentSession):
    def __init__(
        self,
        *,
        client: anthropic.Anthropic,
        model: str,
        system_prompt: str,
        tools: list[dict[str, Any]],
        user_prompt: str,
    ) -> None:
        self._client = client
        self._model = model
        self._system_prompt = system_prompt
        self._tools = tools
        self._messages: list[dict[str, Any]] = [
            {"role": "user", "content": user_prompt}
        ]
        self._last_content: Any = None

    def next(self, tool_results: list[ToolResult] | None = None) -> ModelTurn:
        if tool_results is not None:
            self._messages.append({"role": "assistant", "content": self._last_content})
            self._messages.append(
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "tool_result",
                            "tool_use_id": result.call_id,
                            "content": json.dumps(result.output, ensure_ascii=False),
                        }
                        for result in tool_results
                    ],
                }
            )

        response = self._client.messages.create(
            model=self._model,
            max_tokens=1024,
            system=self._system_prompt,
            tools=cast(list[ToolUnionParam], self._tools),
            messages=cast(list[MessageParam], self._messages),
        )
        self._last_content = response.content

        text = "".join(
            block.text for block in response.content if block.type == "text"
        )
        tool_calls = tuple(
            ToolCall(id=block.id, name=block.name, arguments=block.input)
            for block in response.content
            if block.type == "tool_use"
        )
        return ModelTurn(text=text, tool_calls=tool_calls)
