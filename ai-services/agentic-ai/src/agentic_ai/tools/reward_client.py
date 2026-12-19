import logging
from uuid import UUID

import httpx

from agentic_ai.core.config import get_settings

logger = logging.getLogger(__name__)


class RewardClientError(Exception):
    """Reward Service communication error."""


class RewardNotFoundError(RewardClientError):
    """Reward record does not exist."""


class RewardClient:
    def __init__(self):
        settings = get_settings()
        self.base_url = settings.reward_service_url.rstrip("/")
        self.timeout = 30.0

    async def _get(self, path: str):
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(f"{self.base_url}{path}")

                if response.status_code == 404:
                    try:
                        detail = response.json().get(
                            "detail",
                            "Reward record not found",
                        )
                    except (ValueError, AttributeError):
                        detail = "Reward record not found"

                    raise RewardNotFoundError(str(detail))

                response.raise_for_status()
                return response.json()

        except RewardNotFoundError:
            raise

        except httpx.TimeoutException as exc:
            raise RewardClientError("Reward Service request timed out") from exc

        except httpx.HTTPStatusError as exc:
            raise RewardClientError(
                f"Reward Service returned HTTP {exc.response.status_code}"
            ) from exc

        except httpx.RequestError as exc:
            raise RewardClientError("Unable to connect to Reward Service") from exc

    async def get_by_transaction(self, transaction_id: UUID) -> dict:
        return await self._get(f"/api/v1/rewards/transaction/{transaction_id}")

    async def get_by_customer(self, customer_id: UUID) -> list:
        return await self._get(f"/api/v1/rewards/customer/{customer_id}")


reward_client = RewardClient()
