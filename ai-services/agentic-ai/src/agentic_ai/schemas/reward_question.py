from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field


class RewardQuestionRequest(BaseModel):
    question: str = Field(min_length=5, max_length=2000)
    customer_id: Optional[UUID] = None
    transaction_id: Optional[UUID] = None


class RewardQuestionResponse(BaseModel):
    answer: str
    customer_id: Optional[UUID] = None
    transaction_id: Optional[UUID] = None
    rewards: list[dict] = Field(default_factory=list)
