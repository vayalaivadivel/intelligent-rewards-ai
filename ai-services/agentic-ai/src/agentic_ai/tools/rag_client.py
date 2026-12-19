import logging

import httpx

from agentic_ai.core.config import get_settings

logger = logging.getLogger(__name__)


class RAGClientError(Exception):
    """Raised when communication with the RAG service fails."""


class RAGClient:
    """HTTP client for communicating with the RAG service."""

    def __init__(self) -> None:
        settings = get_settings()
        self.base_url = settings.rag_service_url.rstrip("/")
        self.timeout = 30.0

    async def _post(
        self,
        path: str,
        payload: dict,
        timeout_message: str = "RAG service request timed out",
    ) -> dict:
        try:
            async with httpx.AsyncClient(
                timeout=self.timeout
            ) as client:
                response = await client.post(
                    f"{self.base_url}{path}",
                    json=payload,
                )
                response.raise_for_status()
                return response.json()

        except httpx.TimeoutException as exc:
            logger.error("%s", timeout_message)
            raise RAGClientError(timeout_message) from exc

        except httpx.HTTPStatusError as exc:
            logger.error(
                "RAG service returned HTTP %s",
                exc.response.status_code,
            )
            raise RAGClientError(
                f"RAG service returned HTTP {exc.response.status_code}"
            ) from exc

        except httpx.RequestError as exc:
            logger.error("Unable to connect to RAG service")
            raise RAGClientError(
                "Unable to connect to RAG service"
            ) from exc

    async def ask(self, question: str, top_k: int = 5) -> dict:
        return await self._post(
            "/api/v1/rag/ask",
            {"question": question, "top_k": top_k},
        )

    async def summarize_customer_profile(self, profile: dict) -> dict:
        return await self._post(
            "/api/v1/llm/customer-profile/summary",
            profile,
            timeout_message="Customer profile summarization timed out",
        )

    async def generate(
        self,
        system_prompt: str,
        user_prompt: str,
    ) -> dict:
        return await self._post(
            "/api/v1/llm/generate",
            {
                "system_prompt": system_prompt,
                "user_prompt": user_prompt,
            },
        )


rag_client = RAGClient()
