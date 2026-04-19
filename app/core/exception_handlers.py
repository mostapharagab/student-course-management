from fastapi import Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.exceptions import AppException


async def app_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    exc = exc if isinstance(exc, AppException) else AppException(500, "INTERNAL_ERROR", str(exc))
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error": {"code": exc.code, "message": exc.message},
        },
    )


async def http_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    exc = exc if isinstance(exc, StarletteHTTPException) else StarletteHTTPException(500, str(exc))
    code_map = {
        404: "NOT_FOUND",
        405: "METHOD_NOT_ALLOWED",
        403: "FORBIDDEN",
        401: "UNAUTHORIZED",
    }
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error": {
                "code": code_map.get(exc.status_code, "HTTP_ERROR"),
                "message": exc.detail,
            },
        },
    )


async def validation_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    exc = exc if isinstance(exc, RequestValidationError) else RequestValidationError([])
    errors = [
        f"{' -> '.join(str(l) for l in e['loc'])}: {e['msg']}"
        for e in exc.errors()
    ]
    return JSONResponse(
        status_code=422,
        content={
            "success": False,
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "; ".join(errors),
            },
        },
    )
