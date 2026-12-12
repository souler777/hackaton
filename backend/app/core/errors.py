"""Error shape from docs/api.md: { "detail": string | object, "code"?: string }."""

from typing import Any

from fastapi import FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException


class ApiError(Exception):
    def __init__(self, status: int, code: str, detail: Any = None):
        self.status = status
        self.code = code
        self.detail = detail if detail is not None else code


def not_found(what: str = "not_found") -> ApiError:
    return ApiError(404, what if what.endswith("not_found") else f"{what}_not_found")


def forbidden(code: str = "forbidden", detail: Any = None) -> ApiError:
    return ApiError(403, code, detail)


def conflict(code: str, detail: Any = None) -> ApiError:
    return ApiError(409, code, detail)


def install_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(ApiError)
    async def _api_error(_: Request, exc: ApiError) -> JSONResponse:
        return JSONResponse(status_code=exc.status, content={"detail": jsonable_encoder(exc.detail), "code": exc.code})

    @app.exception_handler(StarletteHTTPException)
    async def _http_error(_: Request, exc: StarletteHTTPException) -> JSONResponse:
        # Framework errors ("Not Found", "Method Not Allowed") → snake_case codes like ours.
        code = exc.detail.strip().lower().replace(" ", "_") if isinstance(exc.detail, str) else "http_error"
        return JSONResponse(
            status_code=exc.status_code,
            content={"detail": jsonable_encoder(exc.detail), "code": code},
            headers=getattr(exc, "headers", None),
        )

    @app.exception_handler(RequestValidationError)
    async def _validation_error(_: Request, exc: RequestValidationError) -> JSONResponse:
        return JSONResponse(
            status_code=422,
            content={"detail": jsonable_encoder(exc.errors()), "code": "validation_error"},
        )
