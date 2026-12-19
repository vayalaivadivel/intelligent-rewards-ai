from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel


class TransactionResponse(BaseModel):
    id: UUID
    transactionReference: str
    customerId: UUID
    cardNetwork: str
    merchantId: str
    merchantName: str
    transactionAmount: Decimal
    currency: str
    transactionStatus: str
    rewardStatus: str
    transactionTimestamp: datetime
    createdAt: datetime
