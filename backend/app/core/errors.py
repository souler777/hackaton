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
        # Only the field and a readable message: no echo of the input and no pydantic internals (ctx, url).
        fields = [{"field": _field(e.get("loc", ())), "message": _message(e)} for e in exc.errors()]
        first = fields[0]["message"] if fields else "Проверьте заполнение полей."
        return JSONResponse(
            status_code=422,
            content={"detail": {"message": first, "fields": fields}, "code": "validation_error"},
        )


def _field(loc) -> str:
    parts = [str(p) for p in loc if p not in ("body", "query", "path")]
    return ".".join(parts) or "body"


_TYPE_TEXT = {
    "missing": "Обязательное поле.",
    "string_too_short": "Слишком коротко.",
    "string_too_long": "Слишком длинно.",
    "value_error": "Некорректное значение.",
    "literal_error": "Недопустимое значение.",
    "json_invalid": "Некорректный JSON.",
    "greater_than_equal": "Слишком маленькое значение.",
    "less_than_equal": "Слишком большое значение.",
}


def _message(e: dict) -> str:
    kind = str(e.get("type", ""))
    msg = str(e.get("msg", ""))
    # Our own validators raise ValueError with a Russian sentence — pass it through.
    if kind == "value_error" and msg.startswith("Value error, "):
        text = msg[len("Value error, "):]
        if any("а" <= ch.lower() <= "я" for ch in text):
            return text
    if "email" in msg.lower() and kind == "value_error":
        return "Некорректный email."
    return _TYPE_TEXT.get(kind, "Некорректное значение.")
