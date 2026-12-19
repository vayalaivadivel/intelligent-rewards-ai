from uuid import uuid4

from fastapi.testclient import TestClient

from agentic_ai.main import app
from agentic_ai.agents.transaction_agent import transaction_agent
from agentic_ai.tools.transaction_client import TransactionClientError

client = TestClient(app)


def transaction_payload(transaction_id):
    return {
        "id": str(transaction_id),
        "transactionReference": "TXN-E2E-001",
        "customerId": str(uuid4()),
        "cardNetwork": "VISA",
        "merchantId": "MERCHANT-001",
        "merchantName": "Demo Merchant",
        "transactionAmount": "125.50",
        "currency": "INR",
        "transactionStatus": "APPROVED",
        "rewardStatus": "PENDING",
        "transactionTimestamp": "2026-12-14T08:00:00Z",
        "createdAt": "2026-12-14T08:00:00Z",
    }


def test_get_transaction(monkeypatch):
    transaction_id = uuid4()
    expected = transaction_payload(transaction_id)

    async def mock_get(value):
        return expected

    monkeypatch.setattr(transaction_agent, "get_transaction", mock_get)

    response = client.get(
        f"/api/v1/agents/transactions/{transaction_id}"
    )

    assert response.status_code == 200
    assert response.json()["transactionReference"] == "TXN-E2E-001"


def test_invalid_transaction_uuid():
    response = client.get(
        "/api/v1/agents/transactions/not-a-uuid"
    )
    assert response.status_code == 422


def test_transaction_not_found(monkeypatch):
    async def mock_get(value):
        raise TransactionClientError(
            "Transaction Service returned HTTP 404"
        )

    monkeypatch.setattr(transaction_agent, "get_transaction", mock_get)

    response = client.get(
        f"/api/v1/agents/transactions/{uuid4()}"
    )
    assert response.status_code == 404


def test_get_by_reference(monkeypatch):
    expected = transaction_payload(uuid4())

    async def mock_get(reference):
        assert reference == "TXN-E2E-001"
        return expected

    monkeypatch.setattr(
        transaction_agent, "get_by_reference", mock_get
    )

    response = client.get(
        "/api/v1/agents/transactions/reference/TXN-E2E-001"
    )

    assert response.status_code == 200
    assert response.json()["transactionReference"] == "TXN-E2E-001"
