from fastapi.testclient import TestClient

from rag_service.main import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200

    assert response.json() == {
        "status": "UP",
        "service": "rag-service",
        "version": "0.1.0",
        "environment": "local",
    }
