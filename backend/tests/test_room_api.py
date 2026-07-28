from fastapi.testclient import TestClient

from app.adapters.outbound.memory_room_repository import (  # pyright: ignore[reportMissingImports]
    InMemoryRoomRepository,
)
from app.application.room_service import (  # pyright: ignore[reportMissingImports]
    RoomService,
)
from app.dependencies import get_room_service  # pyright: ignore[reportMissingImports]
from app.main import API_PREFIX, create_app


class StubScheduleAgent:
    def reply(self, messages) -> str:
        return "화요일 3시는 어때요?"


def create_test_client() -> TestClient:
    application = create_app()
    service = RoomService(
        InMemoryRoomRepository(),
        StubScheduleAgent(),
        id_factory=lambda: "room-1",
    )
    application.dependency_overrides[get_room_service] = lambda: service
    return TestClient(application)


def test_create_room_contract():
    response = create_test_client().post(f"{API_PREFIX}/rooms")

    assert response.status_code == 200
    assert response.json() == {"room_id": "room-1"}


def test_get_messages_contract_and_not_found_status():
    client = create_test_client()
    client.post(f"{API_PREFIX}/rooms")

    response = client.get(f"{API_PREFIX}/rooms/room-1/messages")
    missing_response = client.get(f"{API_PREFIX}/rooms/missing/messages")

    assert response.status_code == 200
    assert response.json() == {"messages": []}
    assert missing_response.status_code == 404
    assert missing_response.json() == {"detail": "room not found"}


def test_post_message_contract():
    client = create_test_client()
    client.post(f"{API_PREFIX}/rooms")

    response = client.post(
        f"{API_PREFIX}/rooms/room-1/messages",
        json={"speaker": "지수", "text": "화요일 가능해"},
    )

    assert response.status_code == 200
    assert response.json() == {
        "room_id": "room-1",
        "messages": [
            {"speaker": "지수", "text": "화요일 가능해"},
        ],
    }


def test_invoke_agent_contract():
    client = create_test_client()
    client.post(f"{API_PREFIX}/rooms")
    client.post(
        f"{API_PREFIX}/rooms/room-1/messages",
        json={"speaker": "지수", "text": "화요일 가능해"},
    )

    response = client.post(f"{API_PREFIX}/rooms/room-1/agent")

    assert response.status_code == 200
    assert response.json() == {
        "room_id": "room-1",
        "messages": [
            {"speaker": "지수", "text": "화요일 가능해"},
            {"speaker": "에이전트", "text": "화요일 3시는 어때요?"},
        ],
        "agent_reply": "화요일 3시는 어때요?",
    }
