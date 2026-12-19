from uuid import UUID

from pydantic import BaseModel, Field


class OrchestrationRequest(BaseModel):
    question: str = Field(min_length=5, max_length=2000)
    customer_id: UUID | None = None
    transaction_id: UUID | None = None


class OrchestrationResponse(BaseModel):
    question: str
    intent: str
    answer: str
    data: dict | None = None
