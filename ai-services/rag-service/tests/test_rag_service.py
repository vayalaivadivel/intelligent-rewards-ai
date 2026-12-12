from types import SimpleNamespace

import pytest

import rag_service.services.rag_service as rag_module


@pytest.fixture
def similarity_threshold(monkeypatch):
    """Use a predictable similarity threshold for unit tests."""
    monkeypatch.setattr(
        rag_module,
        "get_settings",
        lambda: SimpleNamespace(similarity_threshold=0.50),
    )


def test_ask_question_generates_answer_and_sources(
    monkeypatch,
    similarity_threshold,
):
    retrieved_results = [
        {
            "chunk_id": "chunk-001",
            "document_id": "document-001",
            "chunk_index": 2,
            "content": "Reward points expire after 12 months.",
            "cosine_distance": 0.2,
            "similarity_score": 0.8,
        },
        {
            "chunk_id": "chunk-002",
            "document_id": "document-001",
            "chunk_index": 3,
            "content": "Expired points cannot normally be redeemed.",
            "cosine_distance": 0.3,
            "similarity_score": 0.7,
        },
    ]

    def mock_search_documents(db, query, top_k):
        assert query == "When do reward points expire?"
        assert top_k == 2

        return {
            "query": query,
            "total_results": 2,
            "results": retrieved_results,
        }

    def mock_generate_answer(question, context):
        assert question == "When do reward points expire?"
        assert "12 months" in context
        assert "cannot normally be redeemed" in context

        return "Reward points expire after 12 months."

    monkeypatch.setattr(
        rag_module,
        "search_documents",
        mock_search_documents,
    )

    monkeypatch.setattr(
        rag_module.llm_service,
        "generate_answer",
        mock_generate_answer,
    )

    response = rag_module.ask_question(
        db=None,
        question="When do reward points expire?",
        top_k=2,
    )

    assert response["question"] == "When do reward points expire?"
    assert response["answer"] == (
        "Reward points expire after 12 months."
    )

    assert len(response["sources"]) == 2
    assert response["sources"][0]["chunk_index"] == 2
    assert response["sources"][1]["chunk_index"] == 3


def test_ask_question_returns_fallback_when_no_chunks_found(
    monkeypatch,
    similarity_threshold,
):
    def mock_search_documents(db, query, top_k):
        return {
            "query": query,
            "total_results": 0,
            "results": [],
        }

    def mock_generate_answer(question, context):
        pytest.fail("LLM should not be called without retrieved chunks")

    monkeypatch.setattr(
        rag_module,
        "search_documents",
        mock_search_documents,
    )

    monkeypatch.setattr(
        rag_module.llm_service,
        "generate_answer",
        mock_generate_answer,
    )

    response = rag_module.ask_question(
        db=None,
        question="Tell me about cryptocurrency rewards.",
    )

    assert response["question"] == (
        "Tell me about cryptocurrency rewards."
    )
    assert "could not find relevant information" in (
        response["answer"].lower()
    )
    assert response["sources"] == []


def test_ask_question_returns_fallback_when_all_chunks_below_threshold(
    monkeypatch,
    similarity_threshold,
):
    retrieved_results = [
        {
            "chunk_id": "chunk-001",
            "document_id": "document-001",
            "chunk_index": 4,
            "content": "Unrelated rewards policy content.",
            "cosine_distance": 0.55,
            "similarity_score": 0.45,
        },
        {
            "chunk_id": "chunk-002",
            "document_id": "document-001",
            "chunk_index": 0,
            "content": "More unrelated policy content.",
            "cosine_distance": 0.60,
            "similarity_score": 0.40,
        },
    ]

    def mock_search_documents(db, query, top_k):
        return {
            "query": query,
            "total_results": 2,
            "results": retrieved_results,
        }

    def mock_generate_answer(question, context):
        pytest.fail("LLM should not be called when all chunks are below threshold")

    monkeypatch.setattr(
        rag_module,
        "search_documents",
        mock_search_documents,
    )

    monkeypatch.setattr(
        rag_module.llm_service,
        "generate_answer",
        mock_generate_answer,
    )

    response = rag_module.ask_question(
        db=None,
        question="Does the policy support Bitcoin trading?",
    )

    assert "could not find relevant information" in (
        response["answer"].lower()
    )
    assert response["sources"] == []


def test_ask_question_sends_only_relevant_chunks_to_llm(
    monkeypatch,
    similarity_threshold,
):
    retrieved_results = [
        {
            "chunk_id": "chunk-001",
            "document_id": "document-001",
            "chunk_index": 2,
            "content": "Reward points expire after 12 months.",
            "cosine_distance": 0.2,
            "similarity_score": 0.8,
        },
        {
            "chunk_id": "chunk-002",
            "document_id": "document-001",
            "chunk_index": 4,
            "content": "Unrelated cryptocurrency information.",
            "cosine_distance": 0.6,
            "similarity_score": 0.4,
        },
    ]

    def mock_search_documents(db, query, top_k):
        return {
            "query": query,
            "total_results": 2,
            "results": retrieved_results,
        }

    def mock_generate_answer(question, context):
        assert "12 months" in context
        assert "cryptocurrency" not in context

        return "Reward points expire after 12 months."

    monkeypatch.setattr(
        rag_module,
        "search_documents",
        mock_search_documents,
    )

    monkeypatch.setattr(
        rag_module.llm_service,
        "generate_answer",
        mock_generate_answer,
    )

    response = rag_module.ask_question(
        db=None,
        question="When do reward points expire?",
        top_k=2,
    )

    assert response["answer"] == (
        "Reward points expire after 12 months."
    )

    assert len(response["sources"]) == 1
    assert response["sources"][0]["chunk_index"] == 2
    assert response["sources"][0]["similarity_score"] == 0.8


@pytest.mark.parametrize(
    "question",
    [
        "",
        "   ",
    ],
)
def test_ask_question_rejects_empty_question(question):
    with pytest.raises(
        ValueError,
        match="Question cannot be empty",
    ):
        rag_module.ask_question(
            db=None,
            question=question,
        )