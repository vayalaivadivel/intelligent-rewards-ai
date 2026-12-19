"""Deterministic guardrails for evidence-grounded reward explanations.

These checks supplement prompts. They do not replace API authentication,
authorization, service validation, or access-control checks.
"""

import re

_FUTURE_CREDIT_PATTERNS = (
    re.compile(
        r"\b(?:will|should|may|might|could)\s+(?!not\b)"
        r"(?:eventually\s+)?(?:be\s+)?(?:credited|posted|added|awarded)\b",
        re.IGNORECASE,
    ),
    re.compile(
        r"\bonce\b.{0,100}\b(?:status|points?|reward)\b"
        r".{0,100}\b(?:changes?|changes\s+to|is\s+confirmed|becomes?)\b",
        re.IGNORECASE,
    ),
)


def has_unsupported_future_credit_claim(answer: str) -> bool:
    """Return True when an answer predicts reward crediting without evidence."""
    if not isinstance(answer, str) or not answer.strip():
        return False
    lowered = answer.lower()
    for pattern in _FUTURE_CREDIT_PATTERNS:
        for match in pattern.finditer(answer):
            # Statements explicitly expressing uncertainty are not predictions.
            prefix = lowered[max(0, match.start() - 80):match.start()]
            if any(
                marker in prefix
                for marker in (
                    "whether ",
                    "if ",
                    "does not establish ",
                    "cannot establish ",
                    "cannot confirm ",
                    "unable to confirm ",
                    "not known whether ",
                )
            ):
                continue
            return True
    return False


def build_transaction_status_fallback(transaction: dict) -> str:
    """Create a conservative answer using transaction fields only."""
    reference = transaction.get("transaction_reference") or "the transaction"
    transaction_status = transaction.get("transaction_status")
    reward_status = transaction.get("reward_status")

    parts = []
    if transaction_status:
        parts.append(f"The transaction status for {reference} is {transaction_status}.")
    else:
        parts.append(f"The transaction status for {reference} is unavailable.")

    if reward_status:
        parts.append(f"The recorded reward status is {reward_status}.")
    else:
        parts.append("The reward status is unavailable in the transaction data.")

    parts.append(
        "The available transaction data does not establish whether or when "
        "reward points will be credited."
    )
    return " ".join(parts)


def build_missing_reward_fallback(
    findings: dict,
    agent_errors: list[dict] | None = None,
) -> str:
    """Build a deterministic, evidence-based response for a reward investigation."""
    transaction_result = findings.get("transaction") or {}
    transaction = transaction_result.get("transaction") or {}
    reward_result = findings.get("rewards") or {}
    policy_result = findings.get("rewards_policy") or {}

    reference = (
        transaction_result.get("transaction_reference")
        or transaction.get("transaction_reference")
        or "the transaction"
    )

    sections = []

    transaction_status = transaction.get("transaction_status")
    if transaction_status:
        sections.append(f"The transaction status is {transaction_status}.")
    else:
        sections.append("The transaction status could not be confirmed.")

    reward_status = transaction.get("reward_status")
    if reward_status:
        sections.append(f"The transaction service reports reward status {reward_status}.")

    if reward_result.get("lookup_status") == "NOT_FOUND" or (
        reward_result.get("reward_record_found") is False
    ):
        sections.append(
            f"The Reward Service found no matching reward record for {reference}. "
            "The absence of a record does not establish the reason."
        )
    else:
        rewards = reward_result.get("rewards") or []
        if rewards:
            statuses = sorted({
                str(item.get("reward_status"))
                for item in rewards
                if item.get("reward_status")
            })
            if statuses:
                sections.append(
                    "The Reward Service returned a reward record with status "
                    + ", ".join(statuses)
                    + "."
                )
            else:
                sections.append("A reward record was found, but its status is unavailable.")
        else:
            sections.append("The Reward Service did not return a confirmed reward record.")

    sources = policy_result.get("sources")
    if isinstance(sources, list) and sources:
        policy_answer = policy_result.get("answer")
        if isinstance(policy_answer, str) and policy_answer.strip():
            sections.append(f"Policy finding: {policy_answer.strip()}")
        else:
            sections.append("Relevant policy sources were retrieved.")
    else:
        sections.append(
            "No relevant rewards policy evidence was available, so eligibility "
            "and the reason for the missing points cannot be confirmed."
        )

    sections.append(
        "The available findings do not establish whether or when points will be "
        "credited. No future credit date or eligibility conclusion can be confirmed."
    )

    failed = [
        str(item.get("agent"))
        for item in (agent_errors or [])
        if isinstance(item, dict) and item.get("agent")
    ]
    if failed:
        sections.append(
            "The following specialist checks also failed: " + ", ".join(failed) + "."
        )

    return " ".join(sections)
