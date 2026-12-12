from io import BytesIO

from fastapi import HTTPException, UploadFile
from pypdf import PdfReader


async def extract_text(file: UploadFile) -> str:
    content = await file.read()

    await file.seek(0)

    if file.filename and file.filename.lower().endswith(".pdf"):
        try:
            reader = PdfReader(BytesIO(content))

            if reader.is_encrypted:
                raise HTTPException(
                    status_code=400,
                    detail="Encrypted PDF files are not supported",
                )

            extracted_text = "\n".join(
                page.extract_text() or ""
                for page in reader.pages
            )

        except HTTPException:
            raise
        except Exception:
            raise HTTPException(
                status_code=400,
                detail="Unable to read PDF document",
            )

    else:
        try:
            extracted_text = content.decode("utf-8")
        except UnicodeDecodeError:
            raise HTTPException(
                status_code=400,
                detail="TXT file must use UTF-8 encoding",
            )

    if not extracted_text.strip():
        raise HTTPException(
            status_code=400,
            detail="Document contains no extractable text",
        )

    return extracted_text.strip()
