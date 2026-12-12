from pydantic import BaseModel, ConfigDict


class DocumentUploadResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    document_id: str
    filename: str
    content_type: str
    size_bytes: int
    extracted_text: str
    status: str = "EXTRACTED"
