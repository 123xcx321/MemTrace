from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import BaseModel

from memtrace.api.errors import InvalidRequestError
from memtrace.main import create_app


class Payload(BaseModel):
    count: int


def _make_app() -> FastAPI:
    app = create_app()

    @app.post("/validate")
    async def validate(payload: Payload) -> dict[str, int]:
        return {"count": payload.count}

    @app.get("/bad")
    async def bad() -> None:
        raise InvalidRequestError("bad input")

    return app


def test_app_error_envelope() -> None:
    client = TestClient(_make_app())
    response = client.get("/bad", headers={"X-Request-ID": "req-error-001"})
    assert response.status_code == 400
    body = response.json()
    assert body["error"]["code"] == "INVALID_REQUEST"
    assert body["error"]["message"] == "bad input"
    assert body["error"]["request_id"] == "req-error-001"
    assert response.headers["x-request-id"] == "req-error-001"


def test_validation_error_envelope() -> None:
    client = TestClient(_make_app())
    response = client.post("/validate", json={"count": "not-an-int"})
    assert response.status_code == 422
    body = response.json()
    assert body["error"]["code"] == "SCHEMA_INVALID"
    assert body["error"]["details"]
    assert body["error"]["request_id"]
