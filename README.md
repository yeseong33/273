# 일정 조율 에이전트 (Schedule Coordination Agent)

단톡방 스타일 채팅에서 참석자들의 자연어("나 목요일 빼고 다 돼")를 읽어,
겹치는 시간을 찾아 일정을 확정하고 참석자에게 알림까지 보내는 에이전트.

## 구조 (모노레포)

```
273/
├─ frontend/   # Expo (React Native + Web) — 채팅 UI
├─ backend/    # FastAPI — HTTP API와 인메모리 대화 저장
└─ agent/      # Python 에이전트 (LLM + 도구). backend가 함수로 호출.
```

- **frontend**: 단톡방 채팅 화면. `expo start` (모바일) / `expo start --web` (웹).
- **backend**: 채팅 메시지를 받아 `agent`를 호출하고 응답을 반환. 대화/참석자 저장.
- **agent**: 대화에서 참석자별 가능 시간을 추출(LLM)하고, 겹치는 슬롯은 순수 코드로 계산.
- **아키텍처**: 두 Python 패키지 모두 application이 포트를 정의하고 FastAPI, 메모리 저장소,
  Anthropic SDK 같은 외부 기술을 adapter로 연결하는 가벼운 헥사고날 구조를 사용한다.

## 설계 원칙

- **추출은 LLM, 계산은 코드.** 시간 겹침 계산 같은 결정론적 로직은 LLM이 아니라
  `agent/schedule_agent/schedule.py`에서 처리한다. LLM은 자연어 해석·도구 호출 판단·응답 정리만 담당.
- **의존성은 안쪽으로.** 도메인과 애플리케이션 서비스는 FastAPI, 저장 기술,
  Anthropic SDK를 직접 알지 않는다.
- **agent는 backend 내부 패키지.** 필요해지면 별도 서비스로 분리.

## 실행 (프로토타입)

각 폴더 README 참고. 요약:

```bash
# backend + agent
cd backend && python -m venv .venv && source .venv/bin/activate
pip install -e ../agent
pip install -e .
export ANTHROPIC_API_KEY=sk-ant-...
uvicorn app.main:app --reload

# frontend
cd frontend && npm install && npx expo start --web
```
# 273
