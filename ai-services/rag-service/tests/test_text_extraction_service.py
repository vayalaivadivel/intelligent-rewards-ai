import asyncio
from io import BytesIO

import pytest
from fastapi import HTTPException, UploadFile
from fastapi.datastructures import Headers
from pypdf import PdfWriter
from pypdf.generic import (
    DecodedStreamObject,
    DictionaryObject,
    NameObject,
)

from rag_service.services.text_extraction_service import extract_text


def create_upload_file(
    filename: str,
    content: bytes,
    content_type: str,
) -> UploadFile:
    return UploadFile(
        file=BytesIO(content),
        filename=filename,
        headers=Headers({"content-type": content_type}),
    )


def create_blank_pdf() -> bytes:
    writer = PdfWriter()
    writer.add_blank_page(width=300, height=300)

    output = BytesIO()
    writer.write(output)

    return output.getvalue()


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


def test_extract_text_from_txt():
    file = create_upload_file(
        "reward-policy.txt",
        b"Earn 10 points for every 100 rupees spent.",
        "text/plain",
    )

    result = asyncio.run(extract_text(file))

    assert result == "Earn 10 points for every 100 rupees spent."


def test_extract_text_from_pdf():
    file = create_upload_file(
        "reward-policy.pdf",
        create_text_pdf(),
        "application/pdf",
    )

    result = asyncio.run(extract_text(file))

    assert result == "Welcome to Intelligent Rewards AI"


def test_extract_text_rejects_invalid_utf8():
    file = create_upload_file(
        "invalid.txt",
        b"\xff\xfe\xfa",
        "text/plain",
    )

    with pytest.raises(HTTPException) as exc_info:
        asyncio.run(extract_text(file))

    assert exc_info.value.status_code == 400
    assert exc_info.value.detail == "TXT file must use UTF-8 encoding"


def test_extract_text_rejects_malformed_pdf():
    file = create_upload_file(
        "malformed.pdf",
        b"%PDF-1.7 invalid PDF content",
        "application/pdf",
    )

    with pytest.raises(HTTPException) as exc_info:
        asyncio.run(extract_text(file))

    assert exc_info.value.status_code == 400
    assert exc_info.value.detail == "Unable to read PDF document"


def test_extract_text_rejects_pdf_without_extractable_text():
    file = create_upload_file(
        "blank.pdf",
        create_blank_pdf(),
        "application/pdf",
    )

    with pytest.raises(HTTPException) as exc_info:
        asyncio.run(extract_text(file))

    assert exc_info.value.status_code == 400
    assert exc_info.value.detail == "Document contains no extractable text"


def test_extract_text_resets_file_pointer():
    file = create_upload_file(
        "reward-policy.txt",
        b"Reward policy content.",
        "text/plain",
    )

    result = asyncio.run(extract_text(file))

    assert result == "Reward policy content."
    assert file.file.tell() == 0
