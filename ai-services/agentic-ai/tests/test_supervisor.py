import asyncio
from types import SimpleNamespace
from uuid import UUID

import pytest

from agentic_ai.graph import supervisor

CUSTOMER_ID = UUID("290da5ea-fb67-4648-99a6-fa035dd967cb")
TRANSACTION_ID = UUID("d87abd86-9bcd-4d19-97b1-7ef7028b1a56")


class MockRouterLLM:
    def __init__(
        self,
        intent=None,
        additional_agents=None,
        error=None,
    ):
        self.intent = intent
        self.additional_agents = additional_agents or []
        self.error = error

    async def ainvoke(self, messages):
        if self.error:
            raise self.error

        return SimpleNamespace(
            intent=self.intent,
            additional_agents=self.additional_agents,
        )


@pytest.mark.asyncio
async def test_supervisor_routes_customer_question(monkeypatch):
    monkeypatch.setattr(supervisor, "router_llm", MockRouterLLM("customer"))

    async def mock_customer(customer_id):
        return {
            "customer_id": str(customer_id),
            "customer_reference": "CUST-TEST-001",
            "summary": "Customer is active.",
        }

    monkeypatch.setattr(
        supervisor.customer_agent, "get_customer_summary", mock_customer
    )

    result = await supervisor.orchestrate(
        "What is my customer status?",
        customer_id=CUSTOMER_ID,
    )

    assert result["intent"] == "customer"
    assert result["answer"] == "Customer is active."
    assert result["data"]["customer_id"] == str(CUSTOMER_ID)


@pytest.mark.asyncio
async def test_supervisor_routes_transaction_question(monkeypatch):
    monkeypatch.setattr(supervisor, "router_llm", MockRouterLLM("transaction"))

    async def mock_transaction(question):
        return {
            "answer": "Transaction is approved.",
            "transaction_reference": "TXN-TEST-001",
        }

    monkeypatch.setattr(
        supervisor.transaction_agent,
        "answer_question",
        mock_transaction,
    )

    result = await supervisor.orchestrate("Explain transaction TXN-TEST-001")

    assert result["intent"] == "transaction"
    assert result["answer"] == "Transaction is approved."


@pytest.mark.asyncio
async def test_supervisor_routes_rewards_question(monkeypatch):
    monkeypatch.setattr(supervisor, "router_llm", MockRouterLLM("rewards"))

    async def mock_rewards(question, customer_id=None, transaction_id=None):
        return {
            "answer": "50 points earned.",
            "customer_id": customer_id,
            "transaction_id": transaction_id,
            "rewards": [],
        }

    monkeypatch.setattr(supervisor.reward_agent, "answer_question", mock_rewards)

    result = await supervisor.orchestrate(
        "How many points did I earn?",
        transaction_id=TRANSACTION_ID,
    )

    assert result["intent"] == "rewards"
    assert result["answer"] == "50 points earned."


@pytest.mark.asyncio
async def test_supervisor_routes_rewards_policy_question(monkeypatch):
    monkeypatch.setattr(supervisor, "router_llm", MockRouterLLM("rewards_policy"))

    async def mock_policy(question):
        return {
            "question": question,
            "answer": "Points expiry is defined in the policy.",
            "sources": [{"document_id": "policy-001"}],
        }

    monkeypatch.setattr(supervisor.rewards_policy_agent, "answer", mock_policy)

    result = await supervisor.orchestrate("When do reward points expire?")

    assert result["intent"] == "rewards_policy"
    assert "policy" in result["answer"]
    assert len(result["data"]["sources"]) == 1


@pytest.mark.asyncio
async def test_supervisor_requests_missing_customer_id(monkeypatch):
    monkeypatch.setattr(supervisor, "router_llm", MockRouterLLM("customer"))

    result = await supervisor.orchestrate("What is my customer status?")

    assert result["intent"] == "customer"
    assert "customer ID" in result["answer"]
    assert result["data"] is None


@pytest.mark.asyncio
async def test_supervisor_requests_exactly_one_rewards_identifier(monkeypatch):
    monkeypatch.setattr(supervisor, "router_llm", MockRouterLLM("rewards"))

    result = await supervisor.orchestrate("How many points did I earn?")

    assert result["intent"] == "rewards"
    assert "exactly one" in result["answer"]
    assert result["data"] is None

    result_with_both_ids = await supervisor.orchestrate(
        "How many points did I earn?",
        customer_id=CUSTOMER_ID,
        transaction_id=TRANSACTION_ID,
    )

    assert "exactly one" in result_with_both_ids["answer"]
    assert result_with_both_ids["data"] is None


@pytest.mark.asyncio
async def test_supervisor_handles_classification_failure(monkeypatch):
    monkeypatch.setattr(
        supervisor,
        "router_llm",
        MockRouterLLM(error=RuntimeError("LLM unavailable")),
    )

    with pytest.raises(supervisor.SupervisorRoutingError):
        await supervisor.orchestrate("Explain my rewards")


@pytest.mark.asyncio
async def test_supervisor_selects_multiple_agents(monkeypatch):
    monkeypatch.setattr(
        supervisor,
        "router_llm",
        MockRouterLLM(
            intent="transaction",
            additional_agents=["rewards", "rewards_policy"],
        ),
    )

    result = await supervisor.supervisor_node(
        {
            "question": (
                "Why haven't I received reward points " "for transaction TXN-TEST-001?"
            )
        }
    )

    assert result["intent"] == "transaction"
    assert result["selected_agents"] == [
        "transaction",
        "rewards",
        "rewards_policy",
    ]


@pytest.mark.asyncio
async def test_supervisor_executes_collaborative_workflow(monkeypatch):
    monkeypatch.setattr(
        supervisor,
        "router_llm",
        MockRouterLLM(
            intent="transaction",
            additional_agents=["rewards", "rewards_policy"],
        ),
    )

    transaction_calls = []
    reward_calls = []
    policy_calls = []
    synthesis_calls = []

    async def mock_transaction(question):
        transaction_calls.append(question)
        return {
            "transaction_id": str(TRANSACTION_ID),
            "transaction_reference": "TXN-TEST-001",
            "answer": "Transaction was approved.",
            "transaction": {
                "transaction_status": "APPROVED",
                "reward_status": "PENDING",
            },
        }

    async def mock_rewards(question, customer_id=None, transaction_id=None):
        reward_calls.append(
            {
                "question": question,
                "customer_id": customer_id,
                "transaction_id": transaction_id,
            }
        )
        return {
            "answer": "Reward is pending.",
            "customer_id": customer_id,
            "transaction_id": transaction_id,
            "rewards": [
                {
                    "points_earned": 0,
                    "reward_status": "PENDING",
                }
            ],
        }

    async def mock_policy(question):
        policy_calls.append(question)
        return {
            "answer": "Policy requires eligible transactions.",
            "sources": [{"document_id": "policy-001"}],
        }

    async def mock_generate(system_prompt, user_prompt):
        synthesis_calls.append(
            {
                "system_prompt": system_prompt,
                "user_prompt": user_prompt,
            }
        )
        return {
            "answer": (
                "The transaction was approved, but its reward "
                "is still pending. Policy eligibility should "
                "be checked before concluding why points "
                "were not credited."
            )
        }

    monkeypatch.setattr(
        supervisor.transaction_agent,
        "answer_question",
        mock_transaction,
    )
    monkeypatch.setattr(
        supervisor.reward_agent,
        "answer_question",
        mock_rewards,
    )
    monkeypatch.setattr(
        supervisor.rewards_policy_agent,
        "answer",
        mock_policy,
    )
    monkeypatch.setattr(
        supervisor.rag_client,
        "generate",
        mock_generate,
    )

    question = "Why haven't I received reward points " "for transaction TXN-TEST-001?"

    result = await supervisor.orchestrate(question)

    # All three investigation agents must execute.
    assert transaction_calls == [question]
    assert policy_calls == [question]

    # Reward Agent must receive the UUID discovered
    # by the Transaction Agent.
    assert len(reward_calls) == 1
    assert reward_calls[0]["transaction_id"] == TRANSACTION_ID
    assert reward_calls[0]["customer_id"] is None

    # Synthesis must execute after the specialist agents.
    assert len(synthesis_calls) == 1

    synthesis_prompt = synthesis_calls[0]["user_prompt"]
    assert "transaction" in synthesis_prompt
    assert "rewards" in synthesis_prompt
    assert "rewards_policy" in synthesis_prompt

    # Verify the consolidated API response.
    assert result["intent"] == "transaction"
    assert "reward is still pending" in result["answer"]
    assert result["data"]["transaction"]["transaction_reference"] == ("TXN-TEST-001")
    assert result["data"]["rewards"]["rewards"][0]["reward_status"] == ("PENDING")
    assert result["data"]["rewards_policy"]["sources"][0]["document_id"] == (
        "policy-001"
    )


@pytest.mark.asyncio
async def test_investigation_executes_independent_agents_concurrently(
    monkeypatch,
):
    started_agents = set()
    both_agents_started = asyncio.Event()

    async def mock_transaction(question):
        started_agents.add("transaction")

        if len(started_agents) == 2:
            both_agents_started.set()

        await asyncio.wait_for(both_agents_started.wait(), timeout=2)

        return {
            "transaction_id": str(TRANSACTION_ID),
            "answer": "Transaction approved.",
        }

    async def mock_policy(question):
        started_agents.add("policy")

        if len(started_agents) == 2:
            both_agents_started.set()

        await asyncio.wait_for(both_agents_started.wait(), timeout=2)

        return {
            "answer": "Policy evidence retrieved.",
            "sources": [{"document_id": "policy-001"}],
        }

    monkeypatch.setattr(
        supervisor.transaction_agent,
        "answer_question",
        mock_transaction,
    )

    monkeypatch.setattr(
        supervisor.rewards_policy_agent,
        "answer",
        mock_policy,
    )

    result = await supervisor.investigation_node(
        {
            "question": "Investigate this transaction and its policy.",
            "selected_agents": ["transaction", "rewards_policy"],
        }
    )

    assert started_agents == {"transaction", "policy"}
    assert "transaction" in result["findings"]
    assert "rewards_policy" in result["findings"]


@pytest.mark.asyncio
async def test_supervisor_preserves_findings_when_policy_agent_fails(
    monkeypatch,
):
    monkeypatch.setattr(
        supervisor,
        "router_llm",
        MockRouterLLM(
            intent="transaction",
            additional_agents=["rewards", "rewards_policy"],
        ),
    )

    async def mock_transaction(question):
        return {
            "transaction_id": str(TRANSACTION_ID),
            "transaction_reference": "TXN-TEST-001",
            "answer": "Transaction approved.",
        }

    async def mock_policy(question):
        raise RuntimeError("Policy service unavailable")

    async def mock_rewards(question, customer_id=None, transaction_id=None):
        assert transaction_id == TRANSACTION_ID

        return {
            "answer": "Reward is pending.",
            "customer_id": None,
            "transaction_id": transaction_id,
            "rewards": [
                {
                    "points_earned": 0,
                    "reward_status": "PENDING",
                }
            ],
        }

    async def mock_generate(system_prompt, user_prompt):
        assert "Transaction approved." in user_prompt
        assert "Reward is pending." in user_prompt
        assert "Policy service unavailable" in user_prompt

        return {
            "answer": (
                "The transaction was approved and the reward "
                "is pending. Policy evidence is currently unavailable, "
                "so eligibility cannot yet be confirmed."
            )
        }

    monkeypatch.setattr(
        supervisor.transaction_agent,
        "answer_question",
        mock_transaction,
    )

    monkeypatch.setattr(
        supervisor.rewards_policy_agent,
        "answer",
        mock_policy,
    )

    monkeypatch.setattr(
        supervisor.reward_agent,
        "answer_question",
        mock_rewards,
    )

    monkeypatch.setattr(
        supervisor.rag_client,
        "generate",
        mock_generate,
    )

    result = await supervisor.orchestrate(
        "Why haven't I received reward points for transaction TXN-TEST-001?"
    )

    # Successful findings must survive.
    assert result["data"]["transaction"]["transaction_reference"] == ("TXN-TEST-001")

    assert result["data"]["rewards"]["rewards"][0]["reward_status"] == ("PENDING")

    # Failed policy agent must be recorded.
    assert len(result["data"]["agent_errors"]) == 1

    assert result["data"]["agent_errors"][0]["agent"] == ("rewards_policy")

    assert "Policy service unavailable" in (result["data"]["agent_errors"][0]["error"])

    # Synthesis must still produce an answer.
    assert "eligibility cannot yet be confirmed" in result["answer"]


@pytest.mark.asyncio
async def test_supervisor_returns_fallback_when_synthesis_fails(
    monkeypatch,
):
    monkeypatch.setattr(
        supervisor,
        "router_llm",
        MockRouterLLM(
            intent="transaction",
            additional_agents=["rewards", "rewards_policy"],
        ),
    )

    async def mock_transaction(question):
        return {
            "transaction_id": str(TRANSACTION_ID),
            "transaction_reference": "TXN-TEST-001",
            "answer": "Transaction approved.",
        }

    async def mock_rewards(question, customer_id=None, transaction_id=None):
        assert transaction_id == TRANSACTION_ID

        return {
            "answer": "Reward is pending.",
            "customer_id": None,
            "transaction_id": transaction_id,
            "rewards": [
                {
                    "points_earned": 0,
                    "reward_status": "PENDING",
                }
            ],
        }

    async def mock_policy(question):
        return {
            "answer": "Policy evidence retrieved.",
            "sources": [{"document_id": "policy-001"}],
        }

    async def mock_generate(system_prompt, user_prompt):
        raise RuntimeError("RAG synthesis service unavailable")

    monkeypatch.setattr(
        supervisor.transaction_agent,
        "answer_question",
        mock_transaction,
    )
    monkeypatch.setattr(
        supervisor.reward_agent,
        "answer_question",
        mock_rewards,
    )
    monkeypatch.setattr(
        supervisor.rewards_policy_agent,
        "answer",
        mock_policy,
    )
    monkeypatch.setattr(
        supervisor.rag_client,
        "generate",
        mock_generate,
    )

    result = await supervisor.orchestrate(
        "Why haven't I received reward points for transaction TXN-TEST-001?"
    )

    # The orchestration should not fail when synthesis is unavailable.
    assert result["intent"] == "transaction"

    # Specialist findings must remain available.
    assert result["data"]["transaction"]["transaction_reference"] == ("TXN-TEST-001")
    assert result["data"]["rewards"]["rewards"][0]["reward_status"] == ("PENDING")
    assert result["data"]["rewards_policy"]["sources"][0]["document_id"] == (
        "policy-001"
    )

    # The fallback must disclose the synthesis failure.
    assert "synthesis" in result["answer"].lower()
    assert "unavailable" in result["answer"].lower()

    # The fallback should retain the specialist findings.
    assert "Transaction approved." in result["answer"]
    assert "Reward is pending." in result["answer"]


@pytest.mark.asyncio
async def test_supervisor_enforces_collaboration_for_missing_rewards(monkeypatch):
    monkeypatch.setattr(
        supervisor,
        "router_llm",
        MockRouterLLM("rewards"),
    )

    result = await supervisor.supervisor_node(
        {
            "question": (
                "Why have I not received reward points "
                "for transaction TXN-KONG-1001?"
            )
        }
    )

    assert result["intent"] == "rewards"
    assert result["selected_agents"] == [
        "transaction",
        "rewards",
        "rewards_policy",
    ]
    assert "clarification" not in result
