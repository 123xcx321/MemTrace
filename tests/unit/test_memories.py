from fastapi.testclient import TestClient

from memtrace.main import create_app


def test_create_memory_default_importance() -> None:
    app = create_app()
    client = TestClient(app)

    response = client.post(
        "/memories",
        json={
            "user_id": "user-001",
            "content": "用户喜欢喝咖啡",
        },
        headers={"X-Request-ID": "req-test-001"},
    )

    assert response.status_code == 200

    body = response.json()

    assert body["status"] == "ok"
    assert body["user_id"] == "user-001"
    assert body["content"] == "用户喜欢喝咖啡"
    assert body["importance"] == 5
    assert body["request_id"] == "req-test-001"
    assert response.headers["x-request-id"] == "req-test-001"
