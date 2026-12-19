from unittest.mock import AsyncMock
from uuid import uuid4

from fastapi.testclient import TestClient

from agentic_ai.main import app
from agentic_ai.agents.reward_agent import reward_agent
from agentic_ai.tools.rag_client import RAGClientError
from agentic_ai.tools.reward_client import RewardClientError

client = TestClient(app)

CUSTOMER_ID = uuid4()
TRANSACTION_ID = uuid4()


def test_ask_reward_question(monkeypatch):
    async def mock_answer(question, customer_id=None, transaction_id=None):
        return {
            "answer": "Your transaction earned 50 points.",
            "customer_id": None,
            "transaction_id": TRANSACTION_ID,
            "rewards": [{"points_earned": 50, "reward_status": "CALCULATED"}],
        }

    monkeypatch.setattr(reward_agent, "answer_question", mock_answer)

    response = client.post(
        "/api/v1/agents/rewards/ask",
        json={
            "question": "How many points did I earn?",
            "transaction_id": str(TRANSACTION_ID),
        },
    )

    assert response.status_code == 200
    assert response.json()["rewards"][0]["points_earned"] == 50


def test_ask_reward_requires_identifier():
    response = client.post(
        "/api/v1/agents/rewards/ask",
        json={"question": "Explain my reward history."},
    )

    assert response.status_code == 422


def test_ask_reward_not_found(monkeypatch):
    async def mock_answer(question, customer_id=None, transaction_id=None):
        raise RewardClientError("Reward Service returned HTTP 404")

    monkeypatch.setattr(reward_agent, "answer_question", mock_answer)

    response = client.post(
        "/api/v1/agents/rewards/ask",
        json={
            "question": "Explain my reward.",
            "transaction_id": str(TRANSACTION_ID),
        },
    )

    assert response.status_code == 404


def test_ask_reward_llm_unavailable(monkeypatch):
    async def mock_answer(question, customer_id=None, transaction_id=None):
        raise RAGClientError("LLM unavailable")

    monkeypatch.setattr(reward_agent, "answer_question", mock_answer)

    response = client.post(
        "/api/v1/agents/rewards/ask",
        json={
            "question": "Explain my reward.",
            "transaction_id": str(TRANSACTION_ID),
        },
    )

    assert response.status_code == 503
