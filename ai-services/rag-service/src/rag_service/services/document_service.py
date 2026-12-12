from uuid import uuid4

from fastapi import HTTPException, UploadFile


MAX_FILE_SIZE = 10 * 1024 * 1024

ALLOWED_FILE_TYPES = {
    ".pdf": "application/pdf",
    ".txt": "text/plain",
}


async def validate_document(file: UploadFile) -> dict:
    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="Filename is required",
        )

    filename = file.filename.strip()
    extension = filename.lower().rsplit(".", 1)[-1] if "." in filename else ""

    if not extension:
        raise HTTPException(
            status_code=400,
            detail="File extension is missing",
        )

    extension = f".{extension}"

    if extension not in ALLOWED_FILE_TYPES:
        raise HTTPException(
            status_code=415,
            detail="Only PDF and TXT files are supported",
        )

    expected_content_type = ALLOWED_FILE_TYPES[extension]

    if file.content_type != expected_content_type:
        raise HTTPException(
            status_code=415,
            detail="File content type does not match the supported format",
        )

    content = await file.read(MAX_FILE_SIZE + 1)

    await file.seek(0)

    if not content:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty",
        )

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size exceeds the 10 MB limit",
        )

    if extension == ".pdf" and not content.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=400,
            detail="Invalid PDF file signature",
        )

    if extension == ".txt":
        try:
            text = content.decode("utf-8")
        except UnicodeDecodeError:
            raise HTTPException(
                status_code=400,
                detail="TXT file must use UTF-8 encoding",
            )

        if not text.strip():
            raise HTTPException(
                status_code=400,
                detail="TXT file contains no readable text",
            )

    return {
        "document_id": str(uuid4()),
        "filename": filename,
        "content_type": expected_content_type,
        "size_bytes": len(content),
    }
