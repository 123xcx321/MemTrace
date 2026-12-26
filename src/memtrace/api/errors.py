"""Application errors and consistent JSON error envelopes."""

from __future__ import annotations

import logging
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from memtrace.observability.logging import trace_id_var

logger = logging.getLogger(__name__)


class AppError(Exception):
    """Base class for expected application errors."""

    status_code = 500
    code = "INTERNAL_ERROR"

    def __init__(self, message: str, *, details: dict[str, Any] | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.details = details or {}


class InvalidRequestError(AppError):
    status_code = 400
    code = "INVALID_REQUEST"


class ScopeForbiddenError(AppError):
    status_code = 403
    code = "SCOPE_FORBIDDEN"


class MemoryNotFoundError(AppError):
    status_code = 404
    code = "MEMORY_NOT_FOUND"


class IdempotencyConflictError(AppError):
    status_code = 409
    code = "IDEMPOTENCY_CONFLICT"


class SchemaInvalidError(AppError):
    status_code = 422
    code = "SCHEMA_INVALID"


class RateLimitedError(AppError):
    status_code = 429
    code = "RATE_LIMITED"


class ServiceUnavailableError(AppError):
    status_code = 503
    code = "SERVICE_UNAVAILABLE"


def _request_id(request: Request) -> str | None:
    return trace_id_var.get() or getattr(request.state, "request_id", None)


def install_error_handlers(app: FastAPI) -> None:
    """Register handlers producing {"error": {...}} JSON responses."""

    @app.exception_handler(AppError)
    async def handle_app_error(_request: Request, exc: AppError) -> JSONResponse:
        logger.warning(
            "app_error",
            extra={"error_code": exc.code, "status_code": exc.status_code},
        )
        payload: dict[str, Any] = {
            "code": exc.code,
            "message": exc.message,
            "request_id": _request_id(_request),
        }
        if exc.details:
            payload["details"] = exc.details
        return JSONResponse(status_code=exc.status_code, content={"error": payload})

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        errors = [{"loc": list(error["loc"]), "msg": error["msg"]} for error in exc.errors()]
        return JSONResponse(
            status_code=422,
            content={
                "error": {
                    "code": "SCHEMA_INVALID",
                    "message": "Request validation failed",
                    "details": errors,
                    "request_id": _request_id(request),
                }
            },
        )

    @app.exception_handler(Exception)
    async def handle_unexpected_error(request: Request, exc: Exception) -> JSONResponse:
        logger.exception("unhandled_error", extra={"path": request.url.path})
        return JSONResponse(
            status_code=500,
            content={
                "error": {
                    "code": "INTERNAL_ERROR",
                    "message": "Internal server error",
                    "request_id": _request_id(request),
                }
            },
        )
