import pytest

from agentic_ai.agents.rewards_policy_agent import RewardsPolicyAgent
from agentic_ai.tools.rag_client import RAGClientError


class MockRAGClient:
    async def ask(self, question: str, top_k: int = 5) -> dict:
        return {
            "question": question,
            "answer": "Reward points expire according to the rewards policy.",
            "sources": [
                {
                    "document_id": "test-document",
                    "chunk_id": "test-chunk",
                    "chunk_index": 0,
                    "similarity_score": 0.85,
                }
            ],
        }


class MockFailingRAGClient:
    async def ask(self, question: str, top_k: int = 5) -> dict:
        raise RAGClientError("Unable to connect to RAG service")


@pytest.mark.asyncio
async def test_rewards_policy_agent_returns_answer_and_sources():
    agent = RewardsPolicyAgent(rag_client=MockRAGClient())

    result = await agent.answer("When do reward points expire?")

    assert result["question"] == "When do reward points expire?"
    assert "expire" in result["answer"]
    assert len(result["sources"]) == 1
    assert result["sources"][0]["document_id"] == "test-document"


@pytest.mark.asyncio
async def test_rewards_policy_agent_propagates_rag_error():
    agent = RewardsPolicyAgent(rag_client=MockFailingRAGClient())

    with pytest.raises(RAGClientError):
        await agent.answer("When do reward points expire?")


class MockRAGClientNoSources:
    async def ask(self, question: str, top_k: int = 5) -> dict:
        return {
            "question": question,
            "answer": "I could not find relevant information in the rewards policy.",
            "sources": [],
        }


@pytest.mark.asyncio
async def test_rewards_policy_agent_handles_no_sources():
    agent = RewardsPolicyAgent(rag_client=MockRAGClientNoSources())

    result = await agent.answer("Can I earn cryptocurrency rewards?")

    assert result["sources"] == []
    assert "could not find relevant information" in result["answer"]


class MockRAGClientUnsupportedAnswer:
    async def ask(self, question: str, top_k: int = 5) -> dict:
        return {
            "question": question,
            "answer": "Reward points expire after 12 months.",
            "sources": [],
        }


class MockRAGClientInvalidResponse:
    async def ask(self, question: str, top_k: int = 5) -> dict:
        return {
            "question": question,
            "answer": "",
            "sources": [],
        }


@pytest.mark.asyncio
async def test_rewards_policy_agent_does_not_return_answer_without_sources():
    from agentic_ai.agents.rewards_policy_agent import NO_EVIDENCE_ANSWER

    agent = RewardsPolicyAgent(
        rag_client=MockRAGClientUnsupportedAnswer()
    )

    result = await agent.answer("When do reward points expire?")

    assert result["answer"] == NO_EVIDENCE_ANSWER
    assert result["sources"] == []


@pytest.mark.asyncio
async def test_rewards_policy_agent_rejects_invalid_rag_answer():
    agent = RewardsPolicyAgent(
        rag_client=MockRAGClientInvalidResponse()
    )

    with pytest.raises(RAGClientError):
        await agent.answer("When do reward points expire?")
