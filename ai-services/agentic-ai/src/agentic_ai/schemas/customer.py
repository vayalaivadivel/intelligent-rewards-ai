from pydantic import BaseModel


class CustomerSummaryResponse(BaseModel):
    customer_id: str
    customer_reference: str
    summary: str
