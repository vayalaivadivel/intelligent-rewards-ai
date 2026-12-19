from uuid import UUID
from unittest.mock import AsyncMock

from fastapi.testclient import TestClient

from agentic_ai.main import app
import agentic_ai.api.routes.customer as customer_route
from agentic_ai.tools.customer_client import CustomerClientError
from agentic_ai.tools.rag_client import RAGClientError


CUSTOMER_ID = UUID("87fa2b80-6ea8-4ad4-92e6-9148fb6b3a13")

client = TestClient(app)


def test_customer_summary_returns_success(monkeypatch):
    expected = {
        "customer_id": str(CUSTOMER_ID),
        "customer_reference": "CUST-1001",
        "summary": "John Smith is an active customer.",
    }

    mock = AsyncMock(return_value=expected)
    monkeypatch.setattr(
        customer_route.customer_agent,
        "get_customer_summary",
        mock,
    )

    response = client.get(
        f"/api/v1/agents/customers/{CUSTOMER_ID}/summary"
    )

    assert response.status_code == 200
    assert response.json() == expected
    mock.assert_awaited_once_with(CUSTOMER_ID)


def test_customer_summary_handles_customer_service_error(monkeypatch):
    mock = AsyncMock(
        side_effect=CustomerClientError("Customer service returned HTTP 404")
    )
    monkeypatch.setattr(
        customer_route.customer_agent,
        "get_customer_summary",
        mock,
    )

    response = client.get(
        f"/api/v1/agents/customers/{CUSTOMER_ID}/summary"
    )

    assert response.status_code == 502


def test_customer_summary_handles_rag_service_error(monkeypatch):
    mock = AsyncMock(
        side_effect=RAGClientError("Unable to connect to RAG service")
    )
    monkeypatch.setattr(
        customer_route.customer_agent,
        "get_customer_summary",
        mock,
    )

    response = client.get(
        f"/api/v1/agents/customers/{CUSTOMER_ID}/summary"
    )

    assert response.status_code == 503


def test_customer_summary_rejects_invalid_uuid():
    response = client.get(
        "/api/v1/agents/customers/invalid-uuid/summary"
    )

    assert response.status_code == 422
