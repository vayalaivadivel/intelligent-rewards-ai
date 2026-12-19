import pytest
from fastapi.testclient import TestClient

from rag_service.main import app
import rag_service.api.routes.customer_profile as customer_profile_route


@pytest.fixture
def client(app_db_override):
    return TestClient(app)


def test_customer_profile_summary_returns_llm_response(
    client,
    monkeypatch,
):
    def mock_summarize_customer_profile(profile):
        assert profile.customer_reference == "CUST-1001"
        assert profile.first_name == "John"
        assert profile.last_name == "Smith"
        assert profile.status == "ACTIVE"

        return (
            "John Smith is an active customer "
            "registered with the Intelligent Rewards platform."
        )

    monkeypatch.setattr(
        customer_profile_route,
        "summarize_customer_profile",
        mock_summarize_customer_profile,
    )

    response = client.post(
        "/api/v1/llm/customer-profile/summary",
        json={
            "customer_reference": "CUST-1001",
            "first_name": "John",
            "last_name": "Smith",
            "status": "ACTIVE",
        },
    )

    assert response.status_code == 200
    assert "John Smith" in response.json()["summary"]
    assert "active customer" in response.json()["summary"]


def test_customer_profile_summary_rejects_missing_fields(client):
    response = client.post(
        "/api/v1/llm/customer-profile/summary",
        json={
            "customer_reference": "CUST-1001",
            "first_name": "John",
        },
    )

    assert response.status_code == 422


def test_customer_profile_summary_rejects_empty_reference(client):
    response = client.post(
        "/api/v1/llm/customer-profile/summary",
        json={
            "customer_reference": "",
            "first_name": "John",
            "last_name": "Smith",
            "status": "ACTIVE",
        },
    )

    assert response.status_code == 422
