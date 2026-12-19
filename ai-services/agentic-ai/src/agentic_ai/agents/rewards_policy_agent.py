import logging

from agentic_ai.tools.rag_client import RAGClient, RAGClientError

logger = logging.getLogger(__name__)

NO_EVIDENCE_ANSWER = (
    "I could not find relevant information in the available "
    "rewards policy documents. Please refer to the official "
    "rewards policy or contact customer support for clarification."
)


class RewardsPolicyAgent:
    """Agent responsible for answering rewards policy questions."""

    def __init__(self, rag_client: RAGClient | None = None) -> None:
        self.rag_client = rag_client or RAGClient()

    async def answer(self, question: str) -> dict:
        """Answer a rewards policy question using grounded RAG results."""
        try:
            result = await self.rag_client.ask(
                question=question,
                top_k=5,
            )

            if not isinstance(result, dict):
                raise RAGClientError("Invalid response from RAG service")

            answer = result.get("answer")
            sources = result.get("sources")

            if not isinstance(answer, str) or not answer.strip():
                raise RAGClientError(
                    "RAG service returned an invalid policy answer"
                )

            if not isinstance(sources, list):
                raise RAGClientError(
                    "RAG service returned invalid policy sources"
                )

            # Never return a policy claim without supporting evidence.
            if not sources:
                return {
                    "question": question,
                    "answer": NO_EVIDENCE_ANSWER,
                    "sources": [],
                }

            return {
                "question": question,
                "answer": answer,
                "sources": sources,
            }

        except RAGClientError:
            logger.exception(
                "Rewards Policy Agent failed to retrieve policy information"
            )
            raise


rewards_policy_agent = RewardsPolicyAgent()
