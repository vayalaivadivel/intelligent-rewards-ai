from pydantic import BaseModel, Field


class TransactionQuestionRequest(BaseModel):
    question: str = Field(min_length=5, max_length=2000)


class TransactionQuestionResponse(BaseModel):
    transaction_reference: str
    answer: str
    transaction: dict
