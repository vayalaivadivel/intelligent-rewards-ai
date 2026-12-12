from pydantic import BaseModel, Field


class RAGQuestionRequest(BaseModel):
    question: str = Field(
        min_length=1,
        max_length=2000,
        description="Customer question about the rewards policy",
    )
    top_k: int = Field(
        default=5,
        ge=1,
        le=20,
        description="Number of relevant document chunks to retrieve",
    )


class RAGSource(BaseModel):
    document_id: str
    chunk_id: str
    chunk_index: int
    similarity_score: float


class RAGQuestionResponse(BaseModel):
    question: str
    answer: str
    sources: list[RAGSource]
