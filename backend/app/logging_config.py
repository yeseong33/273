"""rich 기반 로깅 설정 — uvicorn 로그를 컬러풀하게 출력한다.

main.py 에서 앱 임포트 시 setup_logging() 을 호출하면
`uvicorn app.main:app` CLI 로 실행해도 색이 입혀진다.
"""

from __future__ import annotations

import logging

import click
import fastapi
import starlette
import uvicorn
from rich.logging import RichHandler


def setup_logging(level: int = logging.INFO) -> None:
    handler = RichHandler(
        rich_tracebacks=True,      # 예외 트레이스백도 예쁘게
        show_path=False,           # 파일 경로 컬럼 숨김 (한 줄 깔끔하게)
        markup=True,
        log_time_format="[%X]",    # [15:50:32]
        tracebacks_suppress=[uvicorn, starlette, fastapi, click],  # 프레임워크 내부 프레임 숨김
        tracebacks_max_frames=3,   # 우리 코드 위주로 최근 프레임만
    )

    logging.basicConfig(
        level=level,
        format="%(message)s",
        datefmt="[%X]",
        handlers=[handler],
        force=True,                # uvicorn 기본 핸들러를 덮어씀
    )

    # uvicorn 이 미리 붙여둔 핸들러를 떼고 루트로 전파시켜 RichHandler 로 통일
    for name in ("uvicorn", "uvicorn.error", "uvicorn.access"):
        uv_logger = logging.getLogger(name)
        uv_logger.handlers.clear()
        uv_logger.propagate = True
