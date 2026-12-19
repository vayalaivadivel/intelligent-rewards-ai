import logging
from uuid import UUID

import httpx

from agentic_ai.core.config import get_settings

logger = logging.getLogger(__name__)


class TransactionClientError(Exception):
    """Transaction Service communication error."""


class TransactionClient:
    def __init__(self):
        settings = get_settings()
        self.base_url = settings.transaction_service_url.rstrip("/")
        self.timeout = 30.0

    async def _get(self, path: str) -> dict:
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(f"{self.base_url}{path}")
                response.raise_for_status()
                return response.json()

        except httpx.TimeoutException as exc:
            raise TransactionClientError(
                "Transaction Service request timed out"
            ) from exc

        except httpx.HTTPStatusError as exc:
            raise TransactionClientError(
                f"Transaction Service returned HTTP {exc.response.status_code}"
            ) from exc

        except httpx.RequestError as exc:
            raise TransactionClientError(
                "Unable to connect to Transaction Service"
            ) from exc

    async def get_transaction(self, transaction_id: UUID) -> dict:
        return await self._get(
            f"/api/v1/transactions/{transaction_id}"
        )

    async def get_by_reference(self, reference: str) -> dict:
        return await self._get(
            f"/api/v1/transactions/reference/{reference}"
        )


transaction_client = TransactionClient()
