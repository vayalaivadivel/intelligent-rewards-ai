from pydantic import BaseModel, Field


class CustomerProfileSummaryRequest(BaseModel):
    customer_reference: str = Field(
        min_length=1,
        max_length=100,
    )
    first_name: str = Field(
        min_length=1,
        max_length=100,
    )
    last_name: str = Field(
        min_length=1,
        max_length=100,
    )
    status: str = Field(
        min_length=1,
        max_length=30,
    )


class CustomerProfileSummaryResponse(BaseModel):
    summary: str
