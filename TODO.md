# TODO

## 목표

FastAPI 백엔드와 일정 조율 에이전트를 가벼운 헥사고날 구조로 분리하면서 기존 HTTP 동작과 일정 계산 동작을 유지한다.

## 작업

### 1. 에이전트 코어와 Anthropic 어댑터 분리

- [x] 에이전트 실행에 필요한 포트를 Python `Protocol`로 정의한다.
- [x] 대화 조율 흐름과 도구 실행을 외부 SDK에 의존하지 않는 애플리케이션 서비스로 분리한다.
- [x] Anthropic SDK 호출을 outbound adapter로 이동하고 기존 `run_agent` 공개 함수의 호환성을 유지한다.
- [x] 가짜 포트를 사용한 에이전트 애플리케이션 서비스 단위 테스트를 추가한다.

### 2. 백엔드 도메인과 애플리케이션 계층 분리

- [x] 방과 메시지 모델을 FastAPI/Pydantic에 의존하지 않는 도메인 계층으로 이동한다.
- [x] 방 저장소와 일정 에이전트 경계를 Python `Protocol` 포트로 정의한다.
- [x] 방 생성, 메시지 조회, 메시지 등록 및 에이전트 응답 저장 흐름을 애플리케이션 서비스로 구현한다.
- [x] 가짜 저장소와 에이전트를 사용한 애플리케이션 서비스 단위 테스트를 추가한다.

### 3. 백엔드 inbound/outbound 어댑터 구성

- [x] 기존 인메모리 저장소를 outbound repository adapter로 이동한다.
- [x] `schedule-agent` 호출을 outbound agent adapter로 감싼다.
- [x] Pydantic 스키마와 FastAPI 라우터를 inbound HTTP adapter로 이동한다.
- [x] `main.py`를 미들웨어 설정, 의존성 조립, 라우터 등록만 담당하도록 축소한다.

### 4. HTTP 계약 회귀 테스트 및 문서화

- [x] 기존 세 엔드포인트의 상태 코드와 응답 구조를 검증하는 API 테스트를 추가한다.
- [x] backend 개발용 테스트 의존성을 `pyproject.toml`에 명시한다.
- [x] 루트와 backend README의 구조 설명을 새 아키텍처에 맞게 갱신한다.

### 5. 전체 검증

- [x] agent 전체 테스트를 실행해 통과를 확인한다.
- [x] backend 전체 테스트를 실행해 통과를 확인한다.
- [x] 변경 파일의 진단 결과에 차단 오류가 없는지 확인한다.

## 비고

- 백엔드와 에이전트 패키지를 모두 리팩터링한다.
- 서비스 단위 테스트와 HTTP API 회귀 테스트를 함께 작성한다.
- 데이터 저장은 계속 인메모리를 사용하며 DB, 인증, 알림, WebSocket은 추가하지 않는다.
- 기존 API 경로와 JSON 필드, `schedule_agent.run_agent` 공개 진입점은 유지한다.
- Java식 계층 과잉을 피하고 외부 경계에만 `Protocol` 포트를 둔다.
