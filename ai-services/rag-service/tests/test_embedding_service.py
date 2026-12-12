from types import SimpleNamespace

import pytest

import rag_service.services.embedding_service as embedding_module
from rag_service.services.embedding_service import EmbeddingService


def create_mock_service(monkeypatch, response_data=None):
    calls = []

    def mock_create(**kwargs):
        calls.append(kwargs)
        return SimpleNamespace(data=response_data or [])

    mock_client = SimpleNamespace(
        embeddings=SimpleNamespace(create=mock_create)
    )

    monkeypatch.setattr(
        embedding_module,
        "OpenAI",
        lambda api_key: mock_client,
    )

    return EmbeddingService(), calls


def test_generate_embeddings_returns_vectors_in_input_order(monkeypatch):
    vector_1 = [0.1] * 1536
    vector_2 = [0.2] * 1536

    response_data = [
        SimpleNamespace(index=1, embedding=vector_2),
        SimpleNamespace(index=0, embedding=vector_1),
    ]

    service, calls = create_mock_service(
        monkeypatch, response_data
    )

    result = service.generate_embeddings(
        ["first document", "second document"]
    )

    assert result == [vector_1, vector_2]
    assert len(calls) == 1
    assert calls[0]["input"] == [
        "first document",
        "second document",
    ]
    assert calls[0]["model"] == "text-embedding-3-small"
    assert calls[0]["dimensions"] == 1536


def test_generate_embedding_returns_single_vector(monkeypatch):
    vector = [0.1] * 1536

    response_data = [
        SimpleNamespace(index=0, embedding=vector)
    ]

    service, calls = create_mock_service(
        monkeypatch, response_data
    )

    result = service.generate_embedding("reward transaction")

    assert result == vector
    assert len(calls) == 1
    assert calls[0]["input"] == ["reward transaction"]


def test_generate_embeddings_returns_empty_list_without_api_call(
    monkeypatch,
):
    service, calls = create_mock_service(monkeypatch)

    result = service.generate_embeddings([])

    assert result == []
    assert calls == []


@pytest.mark.parametrize(
    "texts",
    [
        [""],
        ["   "],
        ["valid text", ""],
    ],
)
def test_generate_embeddings_rejects_empty_text(monkeypatch, texts):
    service, calls = create_mock_service(monkeypatch)

    with pytest.raises(ValueError, match="non-empty"):
        service.generate_embeddings(texts)

    assert calls == []


def test_generate_embedding_rejects_empty_text(monkeypatch):
    service, calls = create_mock_service(monkeypatch)

    with pytest.raises(ValueError, match="cannot be empty"):
        service.generate_embedding("   ")

    assert calls == []
