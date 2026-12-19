from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel


class RewardResponse(BaseModel):
    id: UUID
    rewardReference: str
    transactionId: UUID
    customerId: UUID
    transactionAmount: Decimal
    currency: str
    pointsEarned: int
    rewardStatus: str
    createdAt: datetime
    updatedAt: datetime
