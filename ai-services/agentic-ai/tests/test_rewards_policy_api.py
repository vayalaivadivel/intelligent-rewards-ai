import httpx
import pytest

from agentic_ai.main import app
from agentic_ai.api.routes import rewards_policy as rewards_policy_route
from agentic_ai.tools.rag_client import RAGClientError


API_URL = "/api/v1/agents/rewards-policy/ask"


class MockRewardsPolicyAgent:
    async def answer(self, question: str) -> dict:
        return {
            "question": question,
            "answer": "Reward points expire after 12 months.",
            "sources": [
                {
                    "document_id": "test-document",
                    "chunk_id": "test-chunk",
                    "chunk_index": 0,
                    "similarity_score": 0.85,
                }
            ],
        }


class MockRewardsPolicyAgentNoSources:
    async def answer(self, question: str) -> dict:
        return {
            "question": question,
            "answer": "No relevant policy information was found.",
            "sources": [],
        }


class MockFailingRewardsPolicyAgent:
    async def answer(self, question: str) -> dict:
        raise RAGClientError("RAG service unavailable")


@pytest.mark.asyncio
async def test_rewards_policy_api_success(monkeypatch):
    monkeypatch.setattr(
        rewards_policy_route,
        "rewards_policy_agent",
        MockRewardsPolicyAgent(),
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
    assert response.json()["question"] == "When do reward points expire?"
    assert len(response.json()["sources"]) == 1


@pytest.mark.asyncio
async def test_rewards_policy_api_no_sources(monkeypatch):
    monkeypatch.setattr(
        rewards_policy_route,
        "rewards_policy_agent",
        MockRewardsPolicyAgentNoSources(),
    )

    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app),
        base_url="http://test",
    ) as client:
        response = await client.post(
            API_URL,
            json={"question": "Can I earn cryptocurrency rewards?"},
        )

    assert response.status_code == 200
    assert response.json()["sources"] == []


@pytest.mark.asyncio
async def test_rewards_policy_api_rag_unavailable(monkeypatch):
    monkeypatch.setattr(
        rewards_policy_route,
        "rewards_policy_agent",
        MockFailingRewardsPolicyAgent(),
    )

    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app),
        base_url="http://test",
    ) as client:
        response = await client.post(
            API_URL,
            json={"question": "When do reward points expire?"},
        )

    assert response.status_code == 503


@pytest.mark.asyncio
async def test_rewards_policy_api_empty_question():
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app),
        base_url="http://test",
    ) as client:
        response = await client.post(
            API_URL,
            json={"question": ""},
        )

    assert response.status_code == 422
