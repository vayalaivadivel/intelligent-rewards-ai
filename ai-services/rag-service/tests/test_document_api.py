
import pytest

from io import BytesIO
from uuid import UUID

import rag_service.services.document_processing_service as processing_module

from fastapi.testclient import TestClient
from pypdf import PdfWriter
from pypdf.generic import (
    DecodedStreamObject,
    DictionaryObject,
    NameObject,
)

from rag_service.main import app
from rag_service.repositories import (
    DocumentRepository,
    DocumentChunkRepository,
    DocumentEmbeddingRepository,
)


client = TestClient(app)


@pytest.fixture(autouse=True)
def isolate_database_and_mock_embeddings(
    app_db_override,
    monkeypatch,
):
    def generate_mock_embeddings(texts):
        return [[0.1] * 1536 for _ in texts]

    monkeypatch.setattr(
        processing_module.embedding_service,
        "generate_embeddings",
        generate_mock_embeddings,
    )


def create_text_pdf() -> bytes:
    writer = PdfWriter()
    page = writer.add_blank_page(width=300, height=300)

    font = DictionaryObject({
        NameObject("/Type"): NameObject("/Font"),
        NameObject("/Subtype"): NameObject("/Type1"),
        NameObject("/BaseFont"): NameObject("/Helvetica"),
    })

    font_reference = writer._add_object(font)

    resources = DictionaryObject({
        NameObject("/Font"): DictionaryObject({
            NameObject("/F1"): font_reference,
        }),
    })

    page[NameObject("/Resources")] = resources

    content = DecodedStreamObject()
    content.set_data(
        b"BT /F1 12 Tf 72 720 Td "
        b"(Welcome to Intelligent Rewards AI) Tj ET"
    )

    page[NameObject("/Contents")] = writer._add_object(content)

    output = BytesIO()
    writer.write(output)

    return output.getvalue()


def test_upload_valid_txt_document():
    response = client.post(
        "/api/v1/documents/upload",
        files={
            "file": (
                "reward-policy.txt",
                b"Earn 10 points for every 100 rupees spent.",
                "text/plain",
            )
        },
    )

    assert response.status_code == 201

    body = response.json()

    assert body["filename"] == "reward-policy.txt"
    assert body["content_type"] == "text/plain"
    assert body["size_bytes"] > 0
    assert body["document_id"]
    assert body["status"] == "EMBEDDED"
    assert body["extracted_text"] == (
        "Earn 10 points for every 100 rupees spent."
    )


def test_upload_valid_pdf_document():
    response = client.post(
        "/api/v1/documents/upload",
        files={
            "file": (
                "reward-policy.pdf",
                create_text_pdf(),
                "application/pdf",
            )
        },
    )

    assert response.status_code == 201

    body = response.json()

    assert body["filename"] == "reward-policy.pdf"
    assert body["content_type"] == "application/pdf"
    assert body["status"] == "EMBEDDED"
    assert body["extracted_text"] == "Welcome to Intelligent Rewards AI"


def test_upload_rejects_unsupported_file():
    response = client.post(
        "/api/v1/documents/upload",
        files={
            "file": (
                "reward-policy.docx",
                b"sample content",
                "application/octet-stream",
            )
        },
    )

    assert response.status_code == 415


def test_upload_rejects_empty_file():
    response = client.post(
        "/api/v1/documents/upload",
        files={
            "file": (
                "empty.txt",
                b"",
                "text/plain",
            )
        },
    )

    assert response.status_code == 400


def test_upload_rejects_invalid_pdf():
    response = client.post(
        "/api/v1/documents/upload",
        files={
            "file": (
                "invalid.pdf",
                b"Not a PDF",
                "application/pdf",
            )
        },
    )

    assert response.status_code == 400


def test_upload_preserves_request_id():
    request_id = "rewards-document-upload-123"

    response = client.post(
        "/api/v1/documents/upload",
        headers={"X-Request-ID": request_id},
        files={
            "file": (
                "reward-policy.txt",
                b"Reward policy content.",
                "text/plain",
            )
        },
    )

    assert response.status_code == 201
    assert response.headers["X-Request-ID"] == request_id
    assert response.json()["extracted_text"] == "Reward policy content."


def test_upload_persists_document_in_postgresql(db_session):
    response = client.post(
        "/api/v1/documents/upload",
        files={
            "file": (
                "database-integration-test.txt",
                b"Testing PostgreSQL document persistence.",
                "text/plain",
            )
        },
    )

    assert response.status_code == 201

    body = response.json()
    document_id = UUID(body["document_id"])

    document = DocumentRepository.get_by_id(
        db_session,
        document_id,
    )

    assert document is not None
    assert document.filename == "database-integration-test.txt"
    assert document.content_type == "text/plain"
    assert document.status == "EMBEDDED"
    assert document.size_bytes == len(
        b"Testing PostgreSQL document persistence."
    )

    chunks = DocumentChunkRepository.get_by_document_id(
        db_session,
        document_id,
    )

    assert len(chunks) > 0
    assert all(chunk.token_count > 0 for chunk in chunks)

    embeddings = [
        DocumentEmbeddingRepository.get_by_chunk_id(
            db_session,
            chunk.id,
        )
        for chunk in chunks
    ]

    assert all(embedding is not None for embedding in embeddings)
    assert len(embeddings) == len(chunks)

    assert all(
        embedding.embedding_model == "text-embedding-3-small"
        and embedding.dimensions == 1536
        for embedding in embeddings
    )

    print("Persisted embeddings:", len(embeddings))
    print("Document successfully persisted in PostgreSQL")