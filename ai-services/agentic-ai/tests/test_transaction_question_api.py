from unittest.mock import AsyncMock

from fastapi.testclient import TestClient

from agentic_ai.main import app
from agentic_ai.agents.transaction_agent import transaction_agent
from agentic_ai.tools.rag_client import RAGClientError
from agentic_ai.tools.transaction_client import TransactionClientError

client = TestClient(app)

REFERENCE = "TXN-E2E-ACTIVE-20261205-001"


def test_ask_transaction_question(monkeypatch):
    async def mock_answer(question):
        assert REFERENCE in question
        return {
            "transaction_reference": REFERENCE,
            "answer": "Your transaction was approved.",
            "transaction": {
                "transaction_status": "APPROVED",
                "reward_status": "APPROVED",
            },
        }

    monkeypatch.setattr(
        transaction_agent,
        "answer_question",
        mock_answer,
    )

    response = client.post(
        "/api/v1/agents/transactions/ask",
        json={
            "question": f"What happened to transaction {REFERENCE}?"
        },
    )

    assert response.status_code == 200
    assert response.json()["answer"] == "Your transaction was approved."


def test_ask_transaction_without_reference(monkeypatch):
    async def mock_answer(question):
        raise ValueError("Please include a valid transaction reference.")

    monkeypatch.setattr(
        transaction_agent,
        "answer_question",
        mock_answer,
    )

    response = client.post(
        "/api/v1/agents/transactions/ask",
        json={"question": "What happened to my transaction?"},
    )

    assert response.status_code == 422


def test_ask_transaction_not_found(monkeypatch):
    async def mock_answer(question):
        raise TransactionClientError(
            "Transaction Service returned HTTP 404"
        )

    monkeypatch.setattr(
        transaction_agent,
        "answer_question",
        mock_answer,
    )

    response = client.post(
        "/api/v1/agents/transactions/ask",
        json={"question": f"Explain {REFERENCE}"},
    )

    assert response.status_code == 404


def test_ask_transaction_llm_unavailable(monkeypatch):
    async def mock_answer(question):
        raise RAGClientError("LLM unavailable")

    monkeypatch.setattr(
        transaction_agent,
        "answer_question",
        mock_answer,
    )

    response = client.post(
        "/api/v1/agents/transactions/ask",
        json={"question": f"Explain {REFERENCE}"},
    )

    assert response.status_code == 503
