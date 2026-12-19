from agentic_ai.core.guardrails import (
    build_missing_reward_fallback,
    build_transaction_status_fallback,
    has_unsupported_future_credit_claim,
)


def test_detects_future_credit_predictions():
    assert has_unsupported_future_credit_claim(
        "Your points may be credited once the status changes."
    )


def test_allows_uncertainty_statement_about_future_credit():
    assert not has_unsupported_future_credit_claim(
        "The data does not establish whether points will be credited."
    )


def test_transaction_fallback_does_not_predict_crediting():
    answer = build_transaction_status_fallback(
        {
            "transaction_reference": "TXN-123",
            "transaction_status": "APPROVED",
            "reward_status": "PENDING",
        }
    )
    assert "APPROVED" in answer
    assert "PENDING" in answer
    assert "does not establish whether or when" in answer
    assert not has_unsupported_future_credit_claim(answer)


def test_missing_reward_fallback_reports_no_record_and_no_policy_evidence():
    answer = build_missing_reward_fallback(
        {
            "transaction": {
                "transaction_reference": "TXN-123",
                "transaction": {
                    "transaction_status": "APPROVED",
                    "reward_status": "PENDING",
                },
            },
            "rewards": {
                "lookup_status": "NOT_FOUND",
                "reward_record_found": False,
                "rewards": [],
            },
            "rewards_policy": {"answer": "No evidence", "sources": []},
        }
    )
    assert "APPROVED" in answer
    assert "PENDING" in answer
    assert "no matching reward record" in answer
    assert "eligibility" in answer
    assert not has_unsupported_future_credit_claim(answer)
