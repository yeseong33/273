from fastapi import Request
from fastapi.responses import JSONResponse

async def room_not_found_handler(
    _request: Request, _exception: Exception
) -> JSONResponse:
    return JSONResponse(status_code=404, content={"detail": "room not found"})
