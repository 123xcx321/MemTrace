from fastapi.testclient import TestClient

from memtrace.main import app


def test_health() -> None:
    client = TestClient(app)
    response = client.get("/health", headers={"X-Request-ID": "req-test-123"})
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["version"]
    assert body["request_id"] == "req-test-123"
    assert response.headers["x-request-id"] == "req-test-123"


def test_hello() -> None:
    client = TestClient(app, headers={"X-Request-ID": "req-test-123"})
    response = client.get("/hello")
    assert response.status_code == 200
    body = response.json()
    assert body["message"] == "Hello World"
