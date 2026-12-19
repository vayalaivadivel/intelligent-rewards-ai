import httpx
import pytest

from agentic_ai.main import app
from agentic_ai.api.routes import orchestration as orchestration_route
from agentic_ai.graph.supervisor import SupervisorRoutingError

API_URL = "/api/v1/agents/orchestrate"


@pytest.mark.asyncio
async def test_orchestration_api_success(monkeypatch):
    async def mock_orchestrate(question, customer_id=None, transaction_id=None):
        return {
            "question": question,
            "intent": "rewards_policy",
            "answer": "Points expiry is defined in the policy.",
            "data": {"sources": [{"document_id": "policy-001"}]},
        }

    monkeypatch.setattr(
        orchestration_route, "orchestrate", mock_orchestrate
    )

    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app),
        base_url="http://test",
    ) as client:
        response = await client.post(
            API_URL,
            json={"question": "When do reward points expire?"},
        )

    assert response.status_code == 200
    assert response.json()["intent"] == "rewards_policy"
    assert len(response.json()["data"]["sources"]) == 1


@pytest.mark.asyncio
async def test_orchestration_api_accepts_customer_id(monkeypatch):
    customer_id = "290da5ea-fb67-4648-99a6-fa035dd967cb"

    async def mock_orchestrate(question, customer_id=None, transaction_id=None):
        assert str(customer_id) == "290da5ea-fb67-4648-99a6-fa035dd967cb"
        return {
            "question": question,
            "intent": "customer",
            "answer": "Customer is active.",
            "data": {"customer_id": str(customer_id)},
        }

    monkeypatch.setattr(
        orchestration_route, "orchestrate", mock_orchestrate
    )

    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app),
        base_url="http://test",
    ) as client:
        response = await client.post(
            API_URL,
            json={
                "question": "What is my customer status?",
                "customer_id": customer_id,
            },
        )

    assert response.status_code == 200
    assert response.json()["intent"] == "customer"


@pytest.mark.asyncio
async def test_orchestration_api_routing_failure(monkeypatch):
    async def mock_orchestrate(question, customer_id=None, transaction_id=None):
        raise SupervisorRoutingError("LLM unavailable")

    monkeypatch.setattr(
        orchestration_route, "orchestrate", mock_orchestrate
    )

    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app),
        base_url="http://test",
    ) as client:
        response = await client.post(
            API_URL,
            json={"question": "Explain my rewards"},
        )

    assert response.status_code == 503


@pytest.mark.asyncio
async def test_orchestration_api_rejects_invalid_question():
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app),
        base_url="http://test",
    ) as client:
        response = await client.post(
            API_URL,
            json={"question": "Hi"},
        )

    assert response.status_code == 422
