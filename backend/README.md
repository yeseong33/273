# backend — FastAPI

채팅 메시지를 받아 `agent`를 호출하고 응답을 돌려주는 API. 대화는 프로토타입이라 메모리 저장.

## 실행

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -e ../agent     # 로컬 agent 패키지 먼저
pip install -e .            # backend + fastapi/uvicorn (pyproject.toml)
# 테스트 개발 환경: pip install -e '.[dev]'
export ANTHROPIC_API_KEY=sk-ant-...
uvicorn app.main:app --reload
```

> uv를 쓴다면 `uv sync` 한 번이면 agent까지 함께 설치된다
> (`[tool.uv.sources]`가 로컬 경로를 연결).

## 패키지 관리

의존성은 `pyproject.toml`에 정의한다. 외부 라이브러리(fastapi, uvicorn)와
로컬 `schedule-agent`(= `../agent`)를 함께 선언한다. pip은 로컬 패키지를
editable 선언으로 표현하지 못해, agent를 먼저 `-e`로 설치해 의존성을 충족시킨다.

## 구조

```text
app/
├─ domain/                    # Room, Message와 도메인 예외
├─ application/               # 유스케이스와 repository/agent 포트
├─ adapters/
│  ├─ inbound/http/           # FastAPI router와 Pydantic schema
│  └─ outbound/               # 인메모리 저장소와 schedule-agent 연결
├─ dependencies.py            # 포트와 adapter 조립
└─ main.py                    # FastAPI 설정과 router 등록
```

도메인과 애플리케이션 계층은 FastAPI, 메모리 저장소, `schedule-agent` 구현에
직접 의존하지 않는다. 외부 기술은 adapter를 통해 교체할 수 있다.

## 엔드포인트

- `POST /rooms` → `{ "room_id": "abcd1234" }` 방 생성
- `GET  /rooms/{room_id}/messages` → 메시지 목록
- `POST /rooms/{room_id}/messages` (body: `{ "speaker": "지수", "text": "나 화요일 오후 돼" }`)
  → 메시지 저장 후 에이전트 응답 반환

## 참고

- CORS는 기본적으로 로컬 Expo 웹 주소(`localhost:8081`, `localhost:19006`)를 허용한다.
  다른 주소는 `CORS_ALLOWED_ORIGINS`에 쉼표로 구분해 설정한다.
- `agent`는 별도 서비스가 아니라 이 백엔드가 import 하는 파이썬 패키지다.
