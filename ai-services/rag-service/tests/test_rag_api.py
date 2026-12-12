
import pytest
from fastapi.testclient import TestClient

from rag_service.main import app

import rag_service.api.routes.rag as rag_route


@pytest.fixture
def client(app_db_override):
    return TestClient(app)


def test_rag_ask_returns_answer_and_sources(client, monkeypatch):

    def mock_ask_question(db, question, top_k):
        assert question == "When do reward points expire?"
        assert top_k == 3

        return {
            "question": question,
            "answer": (
                "Reward points expire 12 months after credit."
            ),
            "sources": [
                {
                    "document_id": "document-001",
                    "chunk_id": "chunk-001",
                    "chunk_index": 2,
                    "similarity_score": 0.8,
                }
            ],
        }

    monkeypatch.setattr(
        rag_route,
        "ask_question",
        mock_ask_question,
    )

    response = client.post(
        "/api/v1/rag/ask",
        json={
            "question": "When do reward points expire?",
            "top_k": 3,
        },
    )

    assert response.status_code == 200

    body = response.json()

    assert body["question"] == "When do reward points expire?"
    assert "12 months" in body["answer"]
    assert len(body["sources"]) == 1
    assert body["sources"][0]["chunk_index"] == 2


def test_rag_ask_rejects_empty_question(client):

    response = client.post(
        "/api/v1/rag/ask",
        json={
            "question": "",
            "top_k": 3,
        },
    )

    assert response.status_code == 422


def test_rag_ask_rejects_invalid_top_k(client):

    response = client.post(
        "/api/v1/rag/ask",
        json={
            "question": "When do reward points expire?",
            "top_k": 25,
        },
    )

    assert response.status_code == 422


def test_rag_ask_rejects_missing_question(client):

    response = client.post(
        "/api/v1/rag/ask",
        json={
            "top_k": 3,
        },
    )

    assert response.status_code == 422
