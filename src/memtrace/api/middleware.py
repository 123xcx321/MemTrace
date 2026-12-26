"""HTTP middleware for request/trace correlation."""

from __future__ import annotations

from uuid import uuid4

from starlette.types import ASGIApp, Message, Receive, Scope, Send

from memtrace.observability.logging import trace_id_var


class RequestIdMiddleware:
    """Read/generate X-Request-ID and expose it to logs and responses.

    Implemented as pure ASGI middleware so the context variable remains valid
    for the entire request, including response streaming.
    """

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        request_id = ""
        for key, value in scope.get("headers", []):
            if key.lower() == b"x-request-id":
                request_id = value.decode("latin-1")
                break
        request_id = request_id or uuid4().hex

        state = scope.setdefault("state", {})
        state["request_id"] = request_id
        token = trace_id_var.set(request_id)

        async def send_with_request_id(message: Message) -> None:
            if message["type"] == "http.response.start":
                response_headers = list(message.get("headers", []))
                response_headers.append((b"x-request-id", request_id.encode("latin-1")))
                message["headers"] = response_headers
            await send(message)

        try:
            await self.app(scope, receive, send_with_request_id)
        finally:
            trace_id_var.reset(token)
