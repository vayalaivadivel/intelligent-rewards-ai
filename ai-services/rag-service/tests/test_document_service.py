import asyncio

import pytest
from fastapi import HTTPException
from starlette.datastructures import Headers, UploadFile

from rag_service.services.document_service import validate_document


def create_upload(filename, content, content_type):
    return UploadFile(
        filename=filename,
        file=__import__("io").BytesIO(content),
        headers=Headers({"content-type": content_type}),
    )


def test_valid_txt_document():
    file = create_upload(
        "reward-policy.txt",
        b"Customer earns 10 points for every 100 rupees.",
        "text/plain",
    )

    result = asyncio.run(validate_document(file))

    assert result["filename"] == "reward-policy.txt"
    assert result["content_type"] == "text/plain"
    assert result["size_bytes"] > 0
    assert result["document_id"]


def test_valid_pdf_document():
    file = create_upload(
        "reward-policy.pdf",
        b"%PDF-1.7 sample PDF content",
        "application/pdf",
    )

    result = asyncio.run(validate_document(file))

    assert result["filename"] == "reward-policy.pdf"
    assert result["content_type"] == "application/pdf"


def test_rejects_unsupported_file_type():
    file = create_upload(
        "reward-policy.docx",
        b"sample content",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    )

    with pytest.raises(HTTPException) as exc:
        asyncio.run(validate_document(file))

    assert exc.value.status_code == 415


def test_rejects_empty_file():
    file = create_upload(
        "empty.txt",
        b"",
        "text/plain",
    )

    with pytest.raises(HTTPException) as exc:
        asyncio.run(validate_document(file))

    assert exc.value.status_code == 400


def test_rejects_invalid_pdf_signature():
    file = create_upload(
        "invalid.pdf",
        b"This is not a PDF",
        "application/pdf",
    )

    with pytest.raises(HTTPException) as exc:
        asyncio.run(validate_document(file))

    assert exc.value.status_code == 400


def test_rejects_file_exceeding_size_limit():
    file = create_upload(
        "large.txt",
        b"A" * (10 * 1024 * 1024 + 1),
        "text/plain",
    )

    with pytest.raises(HTTPException) as exc:
        asyncio.run(validate_document(file))

    assert exc.value.status_code == 413


def test_rejects_invalid_utf8_txt():
    file = create_upload(
        "invalid.txt",
        b"\xff\xfe\xfa",
        "text/plain",
    )

    with pytest.raises(HTTPException) as exc:
        asyncio.run(validate_document(file))

    assert exc.value.status_code == 400
