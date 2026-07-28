from typing import Annotated

from fastapi import APIRouter, Depends

from ....application.ports import (  # pyright: ignore[reportMissingImports]
    RoomUseCase,
)
from ....dependencies import get_room_service  # pyright: ignore[reportMissingImports]
from .schemas import (
    AgentReplyResponse,
    MessageSchema,
    MessagesResponse,
    PostMessageResponse,
)

router = APIRouter()


@router.post("/rooms")
def create_room(
    service: Annotated[RoomUseCase, Depends(get_room_service)],
) -> dict[str, str]:
    room = service.create_room()
    return {"room_id": room.id}


@router.get("/rooms/{room_id}/messages")
def get_messages(
    room_id: str,
    service: Annotated[RoomUseCase, Depends(get_room_service)],
) -> MessagesResponse:
    return MessagesResponse(
        messages=[
            MessageSchema.from_domain(message)
            for message in service.get_messages(room_id)
        ]
    )


@router.post("/rooms/{room_id}/messages")
def post_message(
    room_id: str,
    message: MessageSchema,
    service: Annotated[RoomUseCase, Depends(get_room_service)],
) -> PostMessageResponse:
    room = service.post_message(room_id, message.to_domain())
    return PostMessageResponse(
        room_id=room.id,
        messages=[MessageSchema.from_domain(item) for item in room.messages],
    )


@router.post("/rooms/{room_id}/agent")
def invoke_agent(
    room_id: str,
    service: Annotated[RoomUseCase, Depends(get_room_service)],
) -> AgentReplyResponse:
    room, reply_text = service.invoke_agent(room_id)
    return AgentReplyResponse(
        room_id=room.id,
        messages=[MessageSchema.from_domain(item) for item in room.messages],
        agent_reply=reply_text,
    )
