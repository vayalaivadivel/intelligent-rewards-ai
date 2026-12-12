import uuid

from fastapi.testclient import TestClient

from rag_service.main import app

client = TestClient(app)


def test_preserves_valid_request_id():
    request_id = "rewards-12345"

    response = client.get(
        "/health",
        headers={"X-Request-ID": request_id},
    )

    assert response.status_code == 200
    assert response.headers["X-Request-ID"] == request_id


def test_generates_request_id_when_missing():
    response = client.get("/health")

    assert response.status_code == 200

    generated_id = response.headers["X-Request-ID"]

    assert str(uuid.UUID(generated_id)) == generated_id


def test_replaces_invalid_request_id():
    response = client.get(
        "/health",
        headers={"X-Request-ID": "invalid request id"},
    )

    assert response.status_code == 200

    generated_id = response.headers["X-Request-ID"]

    assert str(uuid.UUID(generated_id)) == generated_id


def test_returns_request_id_in_response_header():
    response = client.get("/health")

    assert "X-Request-ID" in response.headers
