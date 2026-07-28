from pydantic import BaseModel

from ....domain.models import Message  # pyright: ignore[reportMissingImports]


class MessageSchema(BaseModel):
    speaker: str
    text: str

    @classmethod
    def from_domain(cls, message: Message) -> "MessageSchema":
        return cls(speaker=message.speaker, text=message.text)

    def to_domain(self) -> Message:
        return Message(speaker=self.speaker, text=self.text)


class MessagesResponse(BaseModel):
    messages: list[MessageSchema]


class PostMessageResponse(BaseModel):
    room_id: str
    messages: list[MessageSchema]


class AgentReplyResponse(BaseModel):
    room_id: str
    messages: list[MessageSchema]
    agent_reply: str
