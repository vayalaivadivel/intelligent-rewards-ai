from pydantic import BaseModel, Field


class RewardsPolicyRequest(BaseModel):
    question: str = Field(
        min_length=1,
        max_length=2000,
        description="Customer rewards policy question",
    )


class RewardsPolicyResponse(BaseModel):
    question: str
    answer: str
    sources: list[dict]
