from app.application.room_service import (  # pyright: ignore[reportMissingImports]
    RoomService,
)
from app.domain.exceptions import (  # pyright: ignore[reportMissingImports]
    RoomNotFoundError,
)
from app.domain.models import Message, Room  # pyright: ignore[reportMissingImports]


class FakeRoomRepository:
    def __init__(self) -> None:
        self.rooms: dict[str, Room] = {}

    def find(self, room_id: str) -> Room | None:
        return self.rooms.get(room_id)

    def save(self, room: Room) -> None:
        self.rooms[room.id] = room


class FakeScheduleAgent:
    def __init__(self, reply: str = "응답") -> None:
        self.reply_text = reply
        self.received_messages: list[Message] = []

    def reply(self, messages) -> str:
        self.received_messages = list(messages)
        return self.reply_text


def test_creates_room_with_generated_id():
    repository = FakeRoomRepository()
    service = RoomService(repository, FakeScheduleAgent(), id_factory=lambda: "room-1")

    room = service.create_room()

    assert room.id == "room-1"
    assert repository.find("room-1") is room


def test_raises_when_room_does_not_exist():
    service = RoomService(FakeRoomRepository(), FakeScheduleAgent())

    try:
        service.get_messages("missing")
    except RoomNotFoundError:
        pass
    else:
        raise AssertionError("RoomNotFoundError was not raised")


def test_posts_user_message_and_stores_agent_reply():
    repository = FakeRoomRepository()
    agent = FakeScheduleAgent(reply="화요일은 어때요?")
    service = RoomService(repository, agent, id_factory=lambda: "room-1")
    service.create_room()

    room, reply = service.post_message(
        "room-1", Message(speaker="지수", text="화요일 가능해")
    )

    assert reply == "화요일은 어때요?"
    assert agent.received_messages == [Message(speaker="지수", text="화요일 가능해")]
    assert room.messages == [
        Message(speaker="지수", text="화요일 가능해"),
        Message(speaker="에이전트", text="화요일은 어때요?"),
    ]
