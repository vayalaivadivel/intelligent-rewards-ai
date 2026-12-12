def test_validation_error_response(client):
    response = client.post(
        "/test-validation",
        json={},
    )

    assert response.status_code == 422

    body = response.json()

    assert body["error"]["code"] == "VALIDATION_ERROR"
    assert body["error"]["message"] == "Request validation failed"
    assert body["error"]["details"]
    assert body["error"]["request_id"]


def test_validation_error_preserves_request_id(client):
    request_id = "rewards-validation-123"

    response = client.post(
        "/test-validation",
        json={},
        headers={"X-Request-ID": request_id},
    )

    assert response.status_code == 422
    assert response.headers["X-Request-ID"] == request_id
    assert response.json()["error"]["request_id"] == request_id


def test_internal_server_error_response(error_client):
    response = error_client.get("/test-error")

    assert response.status_code == 500

    body = response.json()

    assert body["error"]["code"] == "INTERNAL_SERVER_ERROR"
    assert body["error"]["message"] == "An unexpected error occurred"
    assert body["error"]["request_id"]
    assert "Simulated internal server failure" not in response.text


def test_internal_server_error_preserves_request_id(error_client):
    request_id = "rewards-error-123"

    response = error_client.get(
        "/test-error",
        headers={"X-Request-ID": request_id},
    )

    assert response.status_code == 500
    assert response.headers["X-Request-ID"] == request_id
    assert response.json()["error"]["request_id"] == request_id
