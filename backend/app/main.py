"""FastAPI 애플리케이션 조립과 설정."""

import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from scalar_fastapi import get_scalar_api_reference  # pyright: ignore[reportMissingImports]

from app.adapters.inbound.http.errors import (  # pyright: ignore[reportMissingImports]
    room_not_found_handler,
)
from app.adapters.inbound.http.room_router import (  # pyright: ignore[reportMissingImports]
    router as room_router,
)
from app.domain.exceptions import RoomNotFoundError  # pyright: ignore[reportMissingImports]
from app.logging_config import setup_logging

setup_logging()

DEFAULT_CORS_ORIGINS = "http://localhost:8081,http://localhost:19006"
API_PREFIX = "/api/v1"


def create_app() -> FastAPI:
    # 기본 문서(Swagger /docs, ReDoc /redoc)는 끕고 Scalar로 대체한다.
    # /openapi.json 은 그대로 유지된다.
    application = FastAPI(
        title="일정 조율 에이전트 API",
        docs_url=None,
        redoc_url=None,
    )
    cors_origins = [
        origin.strip()
        for origin in os.environ.get(
            "CORS_ALLOWED_ORIGINS", DEFAULT_CORS_ORIGINS
        ).split(",")
        if origin.strip()
    ]
    application.add_middleware(
        CORSMiddleware,
        allow_origins=cors_origins,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    application.add_exception_handler(RoomNotFoundError, room_not_found_handler)
    application.include_router(room_router, prefix=API_PREFIX)

    @application.get("/scalar", include_in_schema=False)
    def scalar_reference() -> HTMLResponse:
        return get_scalar_api_reference(
            openapi_url=application.openapi_url,
            title=application.title,
        )

    return application


app = create_app()
